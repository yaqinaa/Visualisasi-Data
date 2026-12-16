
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

        summary = summary.sort_values("Sub-Category")

        return summary

    # ==================================
    # GENERAL CHART STYLE
    # ==================================
    def chart_style(self, fig):

        fig.update_layout(
            template="plotly_white",
            height=520,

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
    # VISUALISASI 1:
    # TOTAL SALES & PROFIT
    # ==================================
    def sales_profit_chart(self):

        summary = self.prepare_data()

        fig = go.Figure()

        # Total Sales
        fig.add_trace(go.Bar(
            x=summary["Sub-Category"],
            y=summary["Total_Sales"],

            name="Total Sales",

            marker_color="#FFD700",

            text=summary["Total_Sales"],
            texttemplate="$%{text:,.0f}",
            textposition="outside",

            hovertemplate=(
                "Sub-Category: %{x}<br>"
                "Sales: $%{y:,.2f}"
                "<extra></extra>"
            )
        ))

        # Total Profit / Loss
        fig.add_trace(go.Bar(
            x=summary["Sub-Category"],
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
                "Sub-Category: %{x}<br>"
                "Profit: $%{y:,.2f}"
                "<extra></extra>"
            )
        ))

        fig.update_layout(
            title=dict(
                text="Total Sales and Profit by Furniture Sub-Category",
                x=0.02,
                xanchor="left"
            ),

            xaxis_title="Furniture Sub-Category",
            yaxis_title="Amount (USD)",

            barmode="group",
            showlegend=True
        )

        return self.chart_style(fig)

    # ==================================
    # VISUALISASI 2:
    # AVERAGE DISCOUNT & LOSS RATE
    # ==================================
    def discount_loss_chart(self):

        summary = self.prepare_data()

        fig = go.Figure()

        # Average Discount
        fig.add_trace(go.Bar(
            x=summary["Sub-Category"],
            y=summary["Avg_Discount"] * 100,

            name="Average Discount",

            marker_color="#FFD700",

            text=summary["Avg_Discount"] * 100,
            texttemplate="%{text:.2f}%",
            textposition="outside",

            hovertemplate=(
                "Sub-Category: %{x}<br>"
                "Average Discount: %{y:.2f}%"
                "<extra></extra>"
            )
        ))

        # Loss Rate
        fig.add_trace(go.Bar(
            x=summary["Sub-Category"],
            y=summary["Loss_Rate"],

            name="Loss Rate",

            marker_color="#E74C3C",

            text=summary["Loss_Rate"],
            texttemplate="%{text:.2f}%",
            textposition="outside",

            hovertemplate=(
                "Sub-Category: %{x}<br>"
                "Loss Rate: %{y:.2f}%"
                "<extra></extra>"
            )
        ))

        fig.update_layout(
            title=dict(
                text="Average Discount and Loss Rate by Furniture Sub-Category",
                x=0.02,
                xanchor="left"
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
