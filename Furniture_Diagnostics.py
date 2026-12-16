
import pandas as pd
import plotly.graph_objects as go


class FurnitureDiagnostics:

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

        # Filter hanya kategori Furniture
        df = df[
            df["Category"] == "Furniture"
        ].copy()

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
            summary["Total_Profit"] /
            summary["Total_Sales"] * 100
        )

        summary["Loss_Rate"] = (
            summary["Loss_Items"] /
            summary["Total_Items"] * 100
        )

        # Urutan sesuai narasi
        order = [
            "Chairs",
            "Furnishings",
            "Bookcases",
            "Tables"
        ]

        summary["Sub-Category"] = pd.Categorical(
            summary["Sub-Category"],
            categories=order,
            ordered=True
        )

        summary = summary.sort_values(
            "Sub-Category"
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
    def sales_profit_chart(self):

        summary = self.prepare_data()

        fig = go.Figure()

        # Total Sales
        fig.add_trace(go.Bar(
            x=summary["Sub-Category"],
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

        # Total Profit / Loss
        fig.add_trace(go.Bar(
            x=summary["Sub-Category"],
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
                text="Total Sales and Profit by Furniture Sub-Category",
                x=0.02,
                font=dict(size=18)
            ),

            xaxis_title="Furniture Sub-Category",
            yaxis_title="Amount (USD)",

            barmode="group",

            showlegend=True
        )

        return self.chart_style(fig)

    # ==================================
    # VISUALISASI 2: DISCOUNT & LOSS RATE
    # ==================================
    def discount_loss_chart(self):

        summary = self.prepare_data()

        fig = go.Figure()

        # Average Discount
        fig.add_trace(go.Bar(
            x=summary["Sub-Category"],
            y=summary["Avg_Discount"] * 100,

            name="Average Discount",

            marker=dict(
                color=self.colors["discount"],
                line=dict(width=0)
            ),

            text=summary["Avg_Discount"] * 100,
            texttemplate="%{text:.2f}%",
            textposition="outside",

            hovertemplate=(
                "<b>%{x}</b><br>"
                "Average Discount: %{y:.2f}%"
                "<extra></extra>"
            )
        ))

        # Loss Rate
        fig.add_trace(go.Bar(
            x=summary["Sub-Category"],
            y=summary["Loss_Rate"],

            name="Loss Rate",

            marker=dict(
                color=self.colors["loss"],
                line=dict(width=0)
            ),

            text=summary["Loss_Rate"],
            texttemplate="%{text:.2f}%",
            textposition="outside",

            hovertemplate=(
                "<b>%{x}</b><br>"
                "Loss Rate: %{y:.2f}%"
                "<extra></extra>"
            )
        ))

        fig.update_layout(
            title=dict(
                text="Average Discount and Loss Rate by Furniture Sub-Category",
                x=0.02,
                font=dict(size=18)
            ),

            xaxis_title="Furniture Sub-Category",
            yaxis_title="Percentage (%)",

            barmode="group",

            showlegend=True
        )

        fig.update_yaxes(
            ticksuffix="%"
        )

        return self.chart_style(fig)
