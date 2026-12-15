import pandas as pd
import plotly.graph_objects as go


class DiscountAnalytics:
    def __init__(self, df):
        self.df = df.copy()

    def prepare_data(self):
        df = self.df.copy()

        labels = [
            "0%",
            "1%–15%",
            "16%–20%",
            "21%–40%",
            ">40%"
        ]

        df["Discount_Tier"] = pd.cut(
            df["Discount"],
            bins=[-0.001, 0, 0.15, 0.20, 0.40, 1],
            labels=labels
        )

        df["Is_Loss"] = df["Profit"] < 0

        summary = (
            df.groupby("Discount_Tier", observed=True)
            .agg(
                Total_Items=("Profit", "size"),
                Total_Sales=("Sales", "sum"),
                Total_Profit=("Profit", "sum"),
                Loss_Items=("Is_Loss", "sum")
            )
            .reset_index()
        )

        summary["Loss_Rate"] = (
            summary["Loss_Items"] /
            summary["Total_Items"] * 100
        )

        return summary

    # VISUALISASI 1: TOTAL SALES & PROFIT
    def profit_sales_by_tier(self):
        summary = self.prepare_data()

        fig = go.Figure()

        fig.add_trace(go.Bar(
            x=summary["Discount_Tier"],
            y=summary["Total_Sales"],
            name="Total Sales",
            marker_color="#1B2631",
            text=summary["Total_Sales"],
            texttemplate="$%{text:,.0f}",
            textposition="outside",
            hovertemplate="Sales: $%{y:,.2f}<extra></extra>"
        ))

        fig.add_trace(go.Bar(
            x=summary["Discount_Tier"],
            y=summary["Total_Profit"],
            name="Total Profit",
            marker_color=[
                "#2ECC71" if v >= 0 else "#E74C3C"
                for v in summary["Total_Profit"]
            ],
            text=summary["Total_Profit"],
            texttemplate="$%{text:,.0f}",
            textposition="outside",
            hovertemplate="Profit: $%{y:,.2f}<extra></extra>"
        ))

        fig.update_layout(
            title="Total Sales and Profit by Discount Tier",
            xaxis_title="Discount Tier",
            yaxis_title="Amount (USD)",
            barmode="group",
            template="plotly_white",
            height=500,
            legend=dict(orientation="h")
        )

        fig.update_traces(cliponaxis=False)

        return fig

    # VISUALISASI 2: LOSS RATE
    def loss_by_tier(self):
        summary = self.prepare_data()

        fig = go.Figure()

        fig.add_trace(go.Bar(
            x=summary["Discount_Tier"],
            y=summary["Loss_Rate"],
            name="Loss Rate",
            marker_color=[
                "#E74C3C" if v >= 50 else "#FFD700"
                for v in summary["Loss_Rate"]
            ],
            text=summary["Loss_Rate"],
            texttemplate="%{text:.2f}%",
            textposition="outside",
            customdata=summary[
                ["Total_Items", "Loss_Items"]
            ].to_numpy(),
            hovertemplate=(
                "Discount: %{x}<br>"
                "Loss Rate: %{y:.2f}%<br>"
                "Total Items: %{customdata[0]}<br>"
                "Loss Items: %{customdata[1]}"
                "<extra></extra>"
            )
        ))

        fig.update_layout(
            title="Loss Rate by Discount Tier",
            xaxis_title="Discount Tier",
            yaxis_title="Loss Rate (%)",
            yaxis=dict(
                range=[0, 115],
                ticksuffix="%"
            ),
            template="plotly_white",
            height=500,
            showlegend=False
        )

        fig.update_traces(cliponaxis=False)

        return fig