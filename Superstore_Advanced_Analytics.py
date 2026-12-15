
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots


class SuperstoreAdvancedAnalytics:

    def __init__(self, df):
        self.df = df.copy()

        self.colors = {
            "navy": "#243B53",
            "blue": "#3B82F6",
            "green": "#16A34A",
            "red": "#DC2626",
            "gold": "#E3A008",
            "gray": "#94A3B8",
            "light": "#E2E8F0"
        }

        self.template = "plotly_white"

    # ==============================
    # SUMMARY DATA
    # ==============================
    def summary(self, keys):

        s = self.df.groupby(
            keys, as_index=False
        ).agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Orders=("Order ID", "nunique"),
            Avg_Discount=("Discount", "mean")
        )

        s["Margin"] = (
            s["Profit"] /
            s["Sales"].where(s["Sales"].ne(0))
        ) * 100

        return s

    # ==============================
    # GENERAL CHART STYLE
    # ==============================
    def style(self, fig, title, height=480):

        fig.update_layout(
            title=dict(
                text=title,
                x=0.02,
                xanchor="left",
                font=dict(
                    size=19,
                    color="#243B53"
                )
            ),

            template=self.template,
            height=height,

            font=dict(
                family="Arial",
                size=12,
                color="#475569"
            ),

            paper_bgcolor="white",
            plot_bgcolor="white",

            margin=dict(
                l=35,
                r=35,
                t=85,
                b=55
            ),

            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.02,
                xanchor="right",
                x=1
            ),

            hoverlabel=dict(
                bgcolor="white",
                font_size=12,
                font_family="Arial",
                bordercolor="#CBD5E1"
            )
        )

        fig.update_xaxes(
            showgrid=False,
            showline=True,
            linecolor="#E2E8F0",
            zeroline=False
        )

        fig.update_yaxes(
            showgrid=True,
            gridcolor="#EDF2F7",
            zeroline=False
        )

        return fig

    # ==============================
    # HORIZONTAL BAR CHART
    # ==============================
    def horizontal(
        self,
        s,
        label,
        value,
        title,
        axis,
        percent=False,
        loss=False
    ):

        fig = go.Figure()

        if s.empty:

            fig.add_annotation(
                text="No matching data",
                showarrow=False,
                x=0.5,
                y=0.5,
                xref="paper",
                yref="paper",
                font=dict(
                    size=16,
                    color="#94A3B8"
                )
            )

            return self.style(fig, title)

        s = s.copy().sort_values(
            value,
            ascending=True
        )

        vals = s[value].fillna(0)

        if loss:
            colors = [
                self.colors["red"]
            ] * len(s)

        else:
            colors = [
                self.colors["green"] if v >= 0
                else self.colors["red"]
                for v in vals
            ]

        customdata = s[
            ["Sales", "Profit", "Margin", "Orders"]
        ].fillna(0).to_numpy()

        texttemplate = (
            "%{text:.2f}%"
            if percent
            else "$%{text:,.2f}"
        )

        fig.add_trace(
            go.Bar(
                x=vals,
                y=s[label],
                orientation="h",

                marker=dict(
                    color=colors,
                    line=dict(width=0)
                ),

                text=vals,
                texttemplate=texttemplate,
                textposition="outside",
                cliponaxis=False,

                customdata=customdata,

                hovertemplate=(
                    "<b>%{y}</b><br>"
                    "Sales: $%{customdata[0]:,.2f}<br>"
                    "Net Profit: $%{customdata[1]:,.2f}<br>"
                    "Profit Margin: %{customdata[2]:.2f}%<br>"
                    "Orders: %{customdata[3]:,.0f}"
                    "<extra></extra>"
                )
            )
        )

        fig.update_layout(
            showlegend=False,
            bargap=0.35
        )

        fig.update_yaxes(
            title=None,
            categoryorder="array",
            categoryarray=s[label].tolist()
        )

        fig.update_xaxes(
            title=axis,
            tickprefix="" if percent else "$",
            ticksuffix="%" if percent else "",
            zeroline=True,
            zerolinecolor="#94A3B8"
        )

        if percent:
            fig.update_xaxes(tickformat=".1f")

        height = max(
            430,
            35 * len(s) + 130
        )

        return self.style(
            fig,
            title,
            height
        )

    # ==============================
    # 1. NET LOSS BY STATE
    # ==============================
    def net_loss_by_state(self):

        s = self.summary("State")

        s = s[
            s["Profit"] < 0
        ].copy()

        s["Net_Loss"] = -s["Profit"]

        fig = self.horizontal(
            s,
            "State",
            "Net_Loss",
            "States with Net Loss",
            "Net Loss (USD)",
            loss=True
        )

        return fig.update_yaxes(
            autorange="reversed"
        )

    # ==============================
    # 2. PROFIT BY SUBCATEGORY
    # ==============================
    def profit_by_subcategory(self):

        s = self.summary("Sub-Category")

        return self.horizontal(
            s,
            "Sub-Category",
            "Profit",
            "Profit & Loss by Product Sub-Category",
            "Net Profit (USD)"
        )

    # ==============================
    # 3. TOP LOSS CUSTOMERS
    # ==============================
    def top_loss_customers(self):

        s = self.summary(
            ["Customer ID", "Customer Name"]
        )

        s = s[
            s["Profit"] < 0
        ].nsmallest(
            10,
            "Profit"
        ).copy()

        s["Net_Loss"] = -s["Profit"]

        s["Customer"] = (
            s["Customer Name"]
            + " ("
            + s["Customer ID"]
            + ")"
        )

        fig = self.horizontal(
            s,
            "Customer",
            "Net_Loss",
            "Top 10 Customers with Highest Net Loss",
            "Net Loss (USD)",
            loss=True
        )

        return fig.update_yaxes(
            autorange="reversed"
        )

    # ==============================
    # 4. REGIONAL PERFORMANCE
    # ==============================
    def region_performance(self):

        s = self.summary(
            "Region"
        ).sort_values(
            "Sales",
            ascending=False
        )

        fig = make_subplots(
            specs=[
                [{"secondary_y": True}]
            ]
        )

        fig.add_trace(
            go.Bar(
                x=s["Region"],
                y=s["Sales"],
                name="Total Sales",

                marker_color=self.colors["navy"],

                text=s["Sales"],
                texttemplate="$%{text:,.0f}",
                textposition="outside",

                customdata=s[
                    ["Profit", "Margin", "Orders"]
                ].to_numpy(),

                hovertemplate=(
                    "<b>%{x}</b><br>"
                    "Sales: $%{y:,.2f}<br>"
                    "Profit: $%{customdata[0]:,.2f}<br>"
                    "Margin: %{customdata[1]:.2f}%<br>"
                    "Orders: %{customdata[2]:,.0f}"
                    "<extra></extra>"
                )
            ),
            secondary_y=False
        )

        fig.add_trace(
            go.Scatter(
                x=s["Region"],
                y=s["Margin"],
                name="Profit Margin",

                mode="lines+markers+text",

                text=s["Margin"],
                texttemplate="%{text:.2f}%",
                textposition="top center",

                line=dict(
                    color=self.colors["gold"],
                    width=3
                ),

                marker=dict(
                    size=10,
                    color=self.colors["gold"],
                    line=dict(
                        width=2,
                        color="white"
                    )
                ),

                hovertemplate=(
                    "<b>%{x}</b><br>"
                    "Profit Margin: %{y:.2f}%"
                    "<extra></extra>"
                )
            ),
            secondary_y=True
        )

        fig.update_layout(
            barmode="group",
            bargap=0.4
        )

        fig.update_yaxes(
            title_text="Total Sales (USD)",
            tickprefix="$",
            secondary_y=False
        )

        fig.update_yaxes(
            title_text="Profit Margin (%)",
            ticksuffix="%",
            showgrid=False,
            secondary_y=True
        )

        return self.style(
            fig,
            "Regional Sales & Profit Margin Performance",
            500
        )

    # ==============================
    # 5. PROFIT MARGIN BY STATE
    # ==============================
    def margin_by_state(self):

        s = self.summary("State")

        fig = self.horizontal(
            s,
            "State",
            "Margin",
            "Profit Margin by State",
            "Profit Margin (%)",
            percent=True
        )

        # Compact chart for side-by-side layout
        fig.update_layout(
            height=430,
            margin=dict(
                l=35,
                r=65,
                t=85,
                b=55
            )
        )

        fig.update_yaxes(
            autorange="reversed",
            fixedrange=False
        )

        return fig

    # ==============================
    # 6. MONTHLY SEASONALITY
    # ==============================
    def monthly_seasonality(self):

        d = self.df.copy()

        d["Month"] = pd.to_datetime(
            d["Order Date"],
            errors="coerce"
        ).dt.month

        s = (
            d.groupby("Month")[["Sales", "Profit"]]
            .sum()
            .reindex(
                range(1, 13),
                fill_value=0
            )
        )

        months = [
            "Jan", "Feb", "Mar", "Apr",
            "May", "Jun", "Jul", "Aug",
            "Sep", "Oct", "Nov", "Dec"
        ]

        fig = make_subplots(
            specs=[
                [{"secondary_y": True}]
            ]
        )

        fig.add_trace(
            go.Bar(
                x=months,
                y=s["Sales"],
                name="Total Sales",

                marker_color=self.colors["navy"],

                hovertemplate=(
                    "%{x}<br>"
                    "Sales: $%{y:,.2f}"
                    "<extra></extra>"
                )
            ),
            secondary_y=False
        )

        fig.add_trace(
            go.Scatter(
                x=months,
                y=s["Profit"],
                name="Total Profit",

                mode="lines+markers",

                line=dict(
                    color=self.colors["green"],
                    width=3
                ),

                marker=dict(
                    size=8,
                    line=dict(
                        width=2,
                        color="white"
                    )
                ),

                hovertemplate=(
                    "%{x}<br>"
                    "Profit: $%{y:,.2f}"
                    "<extra></extra>"
                )
            ),
            secondary_y=True
        )

        fig.update_layout(
            barmode="group",
            bargap=0.3,
            hovermode="x unified"
        )

        fig.update_yaxes(
            title_text="Total Sales (USD)",
            tickprefix="$",
            secondary_y=False
        )

        fig.update_yaxes(
            title_text="Total Profit (USD)",
            tickprefix="$",
            showgrid=False,
            secondary_y=True
        )

        return self.style(
            fig,
            "Monthly Sales & Profit Seasonality",
            500
        )

    # ==============================
    # 7. SHIPPING PREFERENCE
    # ==============================
    def shipping_preference(self):

        s = (
            self.df.groupby(
                "Ship Mode",
                as_index=False
            )
            .agg(
                Orders=("Order ID", "nunique")
            )
            .sort_values(
                "Orders",
                ascending=False
            )
        )

        color_map = {
            "Standard Class": "#243B53",
            "Second Class": "#3B82F6",
            "First Class": "#16A34A",
            "Same Day": "#E3A008"
        }

        colors = [
            color_map.get(
                mode,
                "#94A3B8"
            )
            for mode in s["Ship Mode"]
        ]

        total = s["Orders"].sum()

        fig = go.Figure(
            go.Pie(
                labels=s["Ship Mode"],
                values=s["Orders"],

                hole=0.65,
                sort=False,
                direction="clockwise",

                marker=dict(
                    colors=colors,
                    line=dict(
                        color="white",
                        width=3
                    )
                ),

                textinfo="label+percent",
                textposition="outside",

                hovertemplate=(
                    "<b>%{label}</b><br>"
                    "Orders: %{value:,}<br>"
                    "Share: %{percent}"
                    "<extra></extra>"
                )
            )
        )

        fig.update_layout(
            showlegend=True,

            legend=dict(
                orientation="h",
                y=-0.08,
                x=0.5,
                xanchor="center"
            ),

            annotations=[
                dict(
                    text=(
                        f"<b>{total:,}</b>"
                        "<br><span style='font-size:12px'>"
                        "Total Orders</span>"
                    ),
                    x=0.5,
                    y=0.5,
                    showarrow=False,
                    font=dict(
                        size=23,
                        color=self.colors["navy"]
                    )
                )
            ],

            margin=dict(
                l=55,
                r=55,
                t=85,
                b=80
            )
        )

        return self.style(
            fig,
            "Shipping Method Distribution",
            500
        )
