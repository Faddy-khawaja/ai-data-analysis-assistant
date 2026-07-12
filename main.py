import os
import sys
from analysis import DatasetAnalyzer
from visualization import ChartGenerator


def rule_based_explanation(grouped_sales, category_col="Category", value_col="Sales"):
    top_category = grouped_sales.idxmax()
    top_value = grouped_sales.max()
    total = grouped_sales.sum()
    percentage = round((top_value / total) * 100, 1)
    return (f"The '{top_category}' {category_col.lower()} contributes the highest {value_col.lower()}, "
            f"accounting for approximately {percentage}% of the total.")


def ai_explanation(grouped_sales, category_col="Category", value_col="Sales"):
    """Optional: uses Claude API if ANTHROPIC_API_KEY is set in environment.
    Falls back to rule-based explanation if no key is found or the call fails."""
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return rule_based_explanation(grouped_sales, category_col, value_col), False

    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)
        data_summary = grouped_sales.to_dict()
        prompt = (
            f"Given this {value_col} totals by {category_col}: {data_summary}. "
            f"Write ONE short, simple sentence (like a data analyst) explaining the key insight. "
            f"No preamble, just the sentence."
        )
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=100,
            messages=[{"role": "user", "content": prompt}],
        )
        text = "".join(block.text for block in response.content if block.type == "text")
        return text.strip(), True
    except Exception as e:
        print(f"[Note] AI explanation failed ({e}), using rule-based explanation instead.\n")
        return rule_based_explanation(grouped_sales, category_col, value_col), False


def ai_answer_question(analyzer, question):
    """Answers a question using Claude API if ANTHROPIC_API_KEY is set.
    The actual computation always comes from rule-based pandas logic (accurate),
    but Claude is used to understand free-form phrasing and phrase the final answer.
    Falls back to pure rule-based answer_question() if no key / call fails."""
    rule_based_answer = analyzer.answer_question(question)
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        return rule_based_answer, False

    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)

        # Give Claude the precomputed facts so it can't hallucinate numbers
        facts = {
            "highest_sales_product": analyzer.highest_sales_product(),
            "average_customer_age": analyzer.average_customer_age(),
            "city_with_max_orders": analyzer.city_with_max_orders(),
            "most_frequent_category": analyzer.most_frequent_category(),
        }
        prompt = (
            f"User question: '{question}'\n"
            f"Precomputed dataset facts: {facts}\n"
            f"Using ONLY these facts, answer the question in one short, clear sentence. "
            f"No preamble."
        )
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=100,
            messages=[{"role": "user", "content": prompt}],
        )
        text = "".join(block.text for block in response.content if block.type == "text")
        return text.strip(), True
    except Exception as e:
        print(f"[Note] AI Q&A failed ({e}), using rule-based answer instead.")
        return rule_based_answer, False



def choose_chart_type():
    options = {"1": "bar", "2": "pie", "3": "line", "4": "histogram"}
    print("Choose a chart type:")
    print("  1) Bar chart   (Sales by Category)")
    print("  2) Pie chart   (Sales share by Category)")
    print("  3) Line chart  (Sales trend by Order)")
    print("  4) Histogram   (Customer Age distribution)")
    choice = input("Enter choice [1-4] (default 1): ").strip()
    return options.get(choice, "bar")


def main():
    print("=== AI Data Analysis Assistant ===\n")

    csv_path = "dataset.csv"
    if len(sys.argv) > 1:
        csv_path = sys.argv[1]

    # Step 1: Load Dataset (with error handling)
    analyzer = DatasetAnalyzer(csv_path)
    try:
        df = analyzer.load_data()
    except (FileNotFoundError, ValueError) as e:
        print(f"Error loading dataset: {e}")
        sys.exit(1)

    print(f"Dataset '{csv_path}' loaded successfully!\n")

    summary = analyzer.summary()
    print("Dataset Summary:")
    for key, value in summary.items():
        print(f"  {key}: {value}")

    # Step 2: Analyze
    print("\n--- Step 2: Dataset Analysis ---")
    stats = analyzer.basic_stats()

    print("\nNumeric Summary:")
    for col, metrics in stats["numeric_summary"].items():
        print(f"  {col}:")
        for metric_name, value in metrics.items():
            if isinstance(value, float):
                print(f"    {metric_name}: {value:.2f}")
            else:
                print(f"    {metric_name}: {value}")

    print("\nCategory Distribution:")
    for col, counts in stats["category_counts"].items():
        print(f"  {col}:")
        for category, count in counts.items():
            print(f"    {category}: {count}")

    # Step 3: Answer fixed questions
    questions = [
        "Which product generated the highest sales?",
        "What is the average age of customers?",
        "Which city has the maximum orders?",
    ]
    print("\n--- Q&A ---")
    for q in questions:
        print(f"Q: {q}")
        answer, used_ai = ai_answer_question(analyzer, q)
        source = "AI" if used_ai else "rule-based"
        print(f"A ({source}): {answer}\n")

    # Step 4: Generate Chart (user can pick type; falls back to bar on bad input)
    chart_gen = ChartGenerator(df)
    chart_type = choose_chart_type()
    try:
        chart_path, grouped_or_data = chart_gen.generate(chart_type)
        print(f"\nChart saved at: {chart_path}")
    except KeyError as e:
        print(f"\nChart generation error: {e}. Falling back to bar chart.")
        chart_path, grouped_or_data = chart_gen.bar_chart()
        print(f"Chart saved at: {chart_path}")

    # Step 5: Explain (AI if available, else rule-based)
    if chart_type in ("bar", "pie"):
        explanation, used_ai = ai_explanation(grouped_or_data)
        source = "AI-generated" if used_ai else "rule-based"
        print(f"\nExplanation ({source}): {explanation}")
    else:
        print("\n(Explanation is generated for bar/pie charts; skipped for this chart type.)")


if __name__ == "__main__":
    main()
