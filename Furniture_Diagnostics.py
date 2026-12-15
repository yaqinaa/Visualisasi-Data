import pandas as pd
import plotly.graph_objects as go

class FurnitureDiagnostics:
    def __init__(self, df):
        self.df = df.copy()

    def prepare_data(self):
        df = self.df.copy()

        # Filter hanya kategori Furniture
        df = df[df["Category"] == "Furniture"].copy()

        # Penanda transaksi rugi
        df["Is_Loss"] = df["Profit"] < 0

        summary = (
            df.groupby("Sub-Category", as_index=False)
            .agg(
                Total_Items=("Profit", "size"),
                Total_Units=("Quantity", "sum"),
                Total_Sales=("Sales", "sum"),
                Total_Profit=("Profit", "sum"),
                Avg_Discount=("Discount", "mean"),
                Loss_Items=("Is_Loss", "sum")
            )
        )

        summary["Margin"] = (
            summary["Total_Profit"] / summary["Total_Sales"] * 100
        )

        summary["Loss_Rate"] = (
            summary["Loss_Items"] / summary["Total_Items"] * 100
        )

        # Urutan sesuai narasi
        order = ["Chairs", "Furnishings", "Bookcases", "Tables"]
        summary["Sub-Category"] = pd.Categorical(
            summary["Sub-Category"],
            categories=order,
            ordered=True
        )
        summary = summary.sort_values("Sub-Category")

        return summary

    # VISUALISASI 1
    def sales_profit_chart(self):
        summary = self.prepare_data()

        fig = go.Figure()

        fig.add_trace(go.Bar(
            x=summary["Sub-Category"],
            y=summary["Total_Sales"],
            name="Total Sales",
            marker_color="#1B2631",
            text=summary["Total_Sales"],
            texttemplate="$%{text:,.0f}",
            textposition="outside",
            hovertemplate="Sub-Category: %{x}<br>Sales: $%{y:,.2f}<extra></extra>"
        ))

        fig.add_trace(go.Bar(
            x=summary["Sub-Category"],
            y=summary["Total_Profit"],
            name="Total Profit",
            marker_color=[
                "#2ECC71" if v >= 0 else "#E74C3C"
                for v in summary["Total_Profit"]
            ],
            text=summary["Total_Profit"],
            texttemplate="$%{text:,.0f}",
            textposition="outside",
            hovertemplate="Sub-Category: %{x}<br>Profit: $%{y:,.2f}<extra></extra>"
        ))

        fig.update_layout(
            title="Total Sales and Profit by Furniture Sub-Category",
            xaxis_title="Furniture Sub-Category",
            yaxis_title="Amount (USD)",
            barmode="group",
            template="plotly_white",
            height=520,
            legend=dict(orientation="h")
        )

        fig.update_traces(cliponaxis=False)
        return fig

    # VISUALISASI 2
    def discount_loss_chart(self):
        summary = self.prepare_data()

        fig = go.Figure()

        fig.add_trace(go.Bar(
            x=summary["Sub-Category"],
            y=summary["Avg_Discount"] * 100,
            name="Average Discount",
            marker_color="#FFD700",
            text=summary["Avg_Discount"] * 100,
            texttemplate="%{text:.2f}%",
            textposition="outside",
            hovertemplate="Sub-Category: %{x}<br>Average Discount: %{y:.2f}%<extra></extra>"
        ))

        fig.add_trace(go.Bar(
            x=summary["Sub-Category"],
            y=summary["Loss_Rate"],
            name="Loss Rate",
            marker_color="#E74C3C",
            text=summary["Loss_Rate"],
            texttemplate="%{text:.2f}%",
            textposition="outside",
            hovertemplate="Sub-Category: %{x}<br>Loss Rate: %{y:.2f}%<extra></extra>"
        ))

        fig.update_layout(
            title="Average Discount and Loss Rate by Furniture Sub-Category",
            xaxis_title="Furniture Sub-Category",
            yaxis_title="Percentage (%)",
            barmode="group",
            template="plotly_white",
            height=520,
            legend=dict(orientation="h")
        )

        fig.update_yaxes(ticksuffix="%")
        fig.update_traces(cliponaxis=False)

        return fig