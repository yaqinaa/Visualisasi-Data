
import pandas as pd
import plotly.graph_objects as go


class DiscountAnalytics:

    def __init__(self, df):
        self.df = df.copy()

        self.colors = {
            "sales": "#D4A72C",
            "profit": "#78A98B",
            "loss": "#D96C6C",
            "discount": "#E5BE55",
            "text": "#E5E7EB",
            "grid": "rgba(148,163,184,0.18)"
        }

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
            template="plotly_dark",

            height=520,

            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",

            font=dict(
                family="Arial",
                size=12,
                color=self.colors["text"]
            ),

            margin=dict(
                l=65,
                r=45,
                t=85,
                b=115
            ),

            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.27,
                xanchor="center",
                x=0.5,
                font=dict(
                    size=12,
                    color=self.colors["text"]
                ),
                bgcolor="rgba(0,0,0,0)"
            ),

            hoverlabel=dict(
                bgcolor="#263445",
                font_color="#FFFFFF",
                font_size=12
            )
        )

        fig.update_xaxes(
            title_standoff=20,
            automargin=True,
            showgrid=False,
            zeroline=False,
            color=self.colors["text"],
            title_font=dict(color=self.colors["text"])
        )

        fig.update_yaxes(
            automargin=True,
            gridcolor=self.colors["grid"],
            zerolinecolor="rgba(148,163,184,0.3)",
            color=self.colors["text"],
            title_font=dict(color=self.colors["text"])
        )

        fig.update_traces(
            cliponaxis=False
        )

        return fig

    # ==================================
    # VISUALISASI 1: SALES & PROFIT
    # ==================================
    def profit_sales_by_tier(self):

        summary = self.prepare_data()

        fig = go.Figure()

        fig.add_trace(go.Bar(
            x=summary["Discount_Tier"],
            y=summary["Total_Sales"],

            name="Total Sales",

            marker=dict(
                color=self.colors["sales"],
                line=dict(width=0)
            ),

            text=summary["Total_Sales"],
            texttemplate="$%{text:,.0f}",
            textposition="outside",

            hovertemplate=(
                "<b>%{x}</b><br>"
                "Sales: $%{y:,.2f}"
                "<extra></extra>"
            )
        ))

        fig.add_trace(go.Bar(
            x=summary["Discount_Tier"],
            y=summary["Total_Profit"],

            name="Total Profit",

            marker=dict(
                color=[
                    self.colors["profit"] if v >= 0
                    else self.colors["loss"]
                    for v in summary["Total_Profit"]
                ],
                line=dict(width=0)
            ),

            text=summary["Total_Profit"],
            texttemplate="$%{text:,.0f}",
            textposition="outside",

            hovertemplate=(
                "<b>%{x}</b><br>"
                "Profit: $%{y:,.2f}"
                "<extra></extra>"
            )
        ))

        fig.update_layout(
            title=dict(
                text="Total Sales and Profit by Discount Tier",
                x=0.02,
                font=dict(size=18)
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

        fig.add_trace(go.Bar(
            x=summary["Discount_Tier"],
            y=summary["Loss_Rate"],

            name="Loss Rate",

            marker=dict(
                color=[
                    self.colors["loss"] if v >= 50
                    else self.colors["discount"]
                    for v in summary["Loss_Rate"]
                ],
                line=dict(width=0)
            ),

            text=summary["Loss_Rate"],
            texttemplate="%{text:.2f}%",
            textposition="outside",

            customdata=summary[
                ["Total_Items", "Loss_Items"]
            ].to_numpy(),

            hovertemplate=(
                "<b>Discount: %{x}</b><br>"
                "Loss Rate: %{y:.2f}%<br>"
                "Total Items: %{customdata[0]:,}<br>"
                "Loss Items: %{customdata[1]:,}"
                "<extra></extra>"
            )
        ))

        fig.update_layout(
            title=dict(
                text="Loss Rate by Discount Tier",
                x=0.02,
                font=dict(size=18)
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
