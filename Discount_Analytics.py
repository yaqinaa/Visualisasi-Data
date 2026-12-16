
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

    # ==================================
    # GENERAL CHART STYLE
    # ==================================
    def chart_style(self, fig):

        fig.update_layout(
            template="plotly_white",
            height=500,

            font=dict(
                family="Arial",
                size=12,
                color="#1B2631"
            ),

            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",

            margin=dict(
                l=65,
                r=35,
                t=85,
                b=110
            ),

            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.25,
                xanchor="center",
                x=0.5,
                font=dict(
                    size=12,
                    color="#1B2631"
                )
            ),

            hoverlabel=dict(
                bgcolor="white",
                font_size=12
            )
        )

        fig.update_xaxes(
            title_standoff=18,
            showgrid=False,
            automargin=True
        )

        fig.update_yaxes(
            automargin=True,
            gridcolor="#E9ECEF",
            zerolinecolor="#CED4DA"
        )

        fig.update_traces(
            cliponaxis=False
        )

        return fig

    # ==================================
    # VISUALISASI 1: TOTAL SALES & PROFIT
    # ==================================
    def profit_sales_by_tier(self):

        summary = self.prepare_data()

        fig = go.Figure()

        # Total Sales
        fig.add_trace(go.Bar(
            x=summary["Discount_Tier"],
            y=summary["Total_Sales"],

            name="Total Sales",

            marker_color="#FFD700",

            text=summary["Total_Sales"],
            texttemplate="$%{text:,.0f}",
            textposition="outside",

            hovertemplate=(
                "Discount: %{x}<br>"
                "Sales: $%{y:,.2f}"
                "<extra></extra>"
            )
        ))

        # Total Profit / Loss
        fig.add_trace(go.Bar(
            x=summary["Discount_Tier"],
            y=summary["Total_Profit"],

            name="Total Profit",

            marker_color=[
                "#FFD700" if v >= 0 else "#E74C3C"
                for v in summary["Total_Profit"]
            ],

            text=summary["Total_Profit"],
            texttemplate="$%{text:,.0f}",
            textposition="outside",

            hovertemplate=(
                "Discount: %{x}<br>"
                "Profit: $%{y:,.2f}"
                "<extra></extra>"
            )
        ))

        fig.update_layout(
            title=dict(
                text="Total Sales and Profit by Discount Tier",
                x=0.02,
                xanchor="left"
            ),

            xaxis_title="Discount Tier",
            yaxis_title="Amount (USD)",

            barmode="group",

            showlegend=True
        )

        return self.chart_style(fig)

    # ==================================
    # VISUALISASI 2: LOSS RATE
    # ==================================
    def loss_by_tier(self):

        summary = self.prepare_data()

        fig = go.Figure()

        # Loss Rate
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
            title=dict(
                text="Loss Rate by Discount Tier",
                x=0.02,
                xanchor="left"
            ),

            xaxis_title="Discount Tier",
            yaxis_title="Loss Rate (%)",

            yaxis=dict(
                range=[0, 115],
                ticksuffix="%"
            ),

            showlegend=False
        )

        return self.chart_style(fig)
