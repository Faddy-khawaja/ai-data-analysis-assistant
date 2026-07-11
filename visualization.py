import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os


class ChartGenerator:
    """Generates various chart types from the dataset with basic error handling."""

    def __init__(self, df, output_dir="charts"):
        self.df = df
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def _save(self, filename):
        path = os.path.join(self.output_dir, filename)
        plt.tight_layout()
        plt.savefig(path)
        plt.close()
        return path

    def bar_chart(self, category_col="Category", value_col="Sales", filename="bar_chart.png"):
        try:
            grouped = self.df.groupby(category_col)[value_col].sum().sort_values(ascending=False)
            plt.figure(figsize=(8, 5))
            bars = plt.bar(grouped.index, grouped.values,
                            color=["#4C72B0", "#DD8452", "#55A868", "#C44E52", "#8172B2"])
            plt.title(f"Total {value_col} by {category_col}", fontsize=14, fontweight="bold")
            plt.xlabel(category_col)
            plt.ylabel(f"Total {value_col}")
            plt.xticks(rotation=15)
            for bar in bars:
                height = bar.get_height()
                plt.text(bar.get_x() + bar.get_width() / 2, height, f"{int(height)}",
                          ha="center", va="bottom", fontsize=9)
            return self._save(filename), grouped
        except KeyError as e:
            raise KeyError(f"Column {e} not found for bar chart.")

    def pie_chart(self, category_col="Category", value_col="Sales", filename="pie_chart.png"):
        try:
            grouped = self.df.groupby(category_col)[value_col].sum().sort_values(ascending=False)
            plt.figure(figsize=(7, 7))
            plt.pie(grouped.values, labels=grouped.index, autopct="%1.1f%%",
                    colors=["#4C72B0", "#DD8452", "#55A868", "#C44E52", "#8172B2"],
                    startangle=90)
            plt.title(f"{value_col} Share by {category_col}", fontsize=14, fontweight="bold")
            return self._save(filename), grouped
        except KeyError as e:
            raise KeyError(f"Column {e} not found for pie chart.")

    def line_chart(self, x_col="OrderID", y_col="Sales", filename="line_chart.png"):
        try:
            data = self.df.sort_values(x_col)
            plt.figure(figsize=(8, 5))
            plt.plot(data[x_col], data[y_col], marker="o", color="#4C72B0", linewidth=2)
            plt.title(f"{y_col} Trend over {x_col}", fontsize=14, fontweight="bold")
            plt.xlabel(x_col)
            plt.ylabel(y_col)
            plt.grid(alpha=0.3)
            return self._save(filename), data[[x_col, y_col]]
        except KeyError as e:
            raise KeyError(f"Column {e} not found for line chart.")

    def histogram(self, col="CustomerAge", bins=10, filename="histogram.png"):
        try:
            plt.figure(figsize=(8, 5))
            plt.hist(self.df[col], bins=bins, color="#55A868", edgecolor="black")
            plt.title(f"Distribution of {col}", fontsize=14, fontweight="bold")
            plt.xlabel(col)
            plt.ylabel("Frequency")
            return self._save(filename), self.df[col]
        except KeyError as e:
            raise KeyError(f"Column {e} not found for histogram.")

    def generate(self, chart_type="bar", **kwargs):
        """Unified entry point. chart_type: 'bar' | 'pie' | 'line' | 'histogram'"""
        chart_type = chart_type.lower()
        if chart_type == "bar":
            return self.bar_chart(**kwargs)
        elif chart_type == "pie":
            return self.pie_chart(**kwargs)
        elif chart_type == "line":
            return self.line_chart(**kwargs)
        elif chart_type == "histogram":
            return self.histogram(**kwargs)
        else:
            raise ValueError(f"Unknown chart_type '{chart_type}'. Choose bar, pie, line, or histogram.")
