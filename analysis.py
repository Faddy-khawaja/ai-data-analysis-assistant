import pandas as pd


class DatasetAnalyzer:
    """Handles loading, summarizing, and analyzing the CSV dataset."""

    def __init__(self, filepath: str):
        self.filepath = filepath
        self.df = None

    def load_data(self):
        try:
            self.df = pd.read_csv(self.filepath)
        except FileNotFoundError:
            raise FileNotFoundError(
                f"CSV file '{self.filepath}' not found. Check the file path/name."
            )
        except pd.errors.EmptyDataError:
            raise ValueError(f"CSV file '{self.filepath}' is empty.")
        except pd.errors.ParserError:
            raise ValueError(f"CSV file '{self.filepath}' is malformed and could not be parsed.")

        if self.df.empty:
            raise ValueError("Dataset loaded but contains no rows.")
        return self.df

    def summary(self) -> dict:
        return {
            "rows": self.df.shape[0],
            "columns": self.df.shape[1],
            "column_names": list(self.df.columns),
            "missing_values": self.df.isnull().sum().to_dict(),
            "data_types": self.df.dtypes.astype(str).to_dict(),
        }

    def basic_stats(self) -> dict:
        numeric_summary = self.df.describe(include="number").to_dict()
        category_counts = {
            col: self.df[col].value_counts().to_dict()
            for col in self.df.select_dtypes(include="object").columns
        }
        return {"numeric_summary": numeric_summary, "category_counts": category_counts}

    # ---- Predefined question handlers (rule-based) ----
    def highest_sales_product(self):
        row = self.df.loc[self.df["Sales"].idxmax()]
        return row["Product"], row["Sales"]

    def average_customer_age(self):
        return round(self.df["CustomerAge"].mean(), 2)

    def city_with_max_orders(self):
        counts = self.df["City"].value_counts()
        return counts.idxmax(), counts.max()

    def most_frequent_category(self):
        counts = self.df["Category"].value_counts()
        return counts.idxmax(), counts.max()

    def answer_question(self, question: str) -> str:
        if self.df is None:
            return "Dataset not loaded yet. Call load_data() first."

        q = question.lower().strip()
        if not q:
            return "Please provide a non-empty question."

        try:
            if "highest sales" in q or "top product" in q:
                product, sales = self.highest_sales_product()
                return f"The product with the highest sales is '{product}' with sales of {sales}."
            elif "average age" in q:
                avg = self.average_customer_age()
                return f"The average age of customers is {avg} years."
            elif "maximum orders" in q or "most orders" in q:
                city, count = self.city_with_max_orders()
                return f"'{city}' has the maximum number of orders ({count})."
            elif "most frequently" in q or "most frequent category" in q:
                cat, count = self.most_frequent_category()
                return f"'{cat}' is the most frequent category, appearing {count} times."
            else:
                return "Sorry, I couldn't map this question to a known analysis. Try rephrasing."
        except KeyError as e:
            return f"Required column {e} not found in dataset."
        except Exception as e:
            return f"Could not answer question due to an error: {e}"
