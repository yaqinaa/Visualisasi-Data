import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

TIERS = ['0%', '1–15%', '16–20%', '21–40%', '>40%']

class DiscountAnalytics:
    def __init__(self, data):
        self.data = data.copy()
        self.data['Discount_Tier'] = pd.cut(self.data['Discount'], [-0.001, 0, .15, .20, .40, 1], labels=TIERS)
        self.data['Profit_Margin'] = self.data['Profit'].div(self.data['Sales'].replace(0, float('nan'))) * 100
        self.data['Shipping_Days'] = (pd.to_datetime(self.data['Ship Date']) - pd.to_datetime(self.data['Order Date'])).dt.days
        self.data['Loss'] = self.data['Profit'] < 0

    def summary(self):
        t = self.data.groupby('Discount_Tier', observed=False).agg(Items=('Profit','size'), Sales=('Sales','sum'), Profit=('Profit','sum'), Loss_Rate=('Loss','mean')).reset_index()
        t['Loss_Rate'] *= 100
        t['Margin'] = 100 * t['Profit'].div(t['Sales'].replace(0, float('nan')))
        return t

    def profit_by_tier(self):
        t = self.summary()
        fig = px.bar(t, x='Discount_Tier', y='Profit', text_auto='$,.2f', title='Total Profit by Discount Tier', category_orders={'Discount_Tier': TIERS})
        fig.update_traces(marker_color=['#16A34A' if x >= 0 else '#DC2626' for x in t.Profit], textposition='outside', cliponaxis=False)
        fig.update_layout(xaxis_title='Discount Tier', yaxis_title='Total Profit (USD)', yaxis_tickprefix='$')
        return fig

    def loss_by_tier(self):
        t = self.summary()
        fig = px.bar(t, x='Discount_Tier', y='Loss_Rate', text_auto='.2f', title='Loss Rate by Discount Tier', category_orders={'Discount_Tier': TIERS})
        fig.update_traces(marker_color=['#DC2626' if x > 50 else '#EAB308' for x in t.Loss_Rate], texttemplate='%{y:.2f}%', textposition='outside', cliponaxis=False)
        fig.update_layout(xaxis_title='Discount Tier', yaxis_title='Loss Rate (%)', yaxis_range=[0,115])
        return fig

    def correlation(self):
        cols = ['Discount','Quantity','Shipping_Days','Profit','Profit_Margin']
        c = self.data[cols].corr(method='pearson')
        fig = go.Figure(go.Heatmap(z=c.values, x=cols, y=cols, zmin=-1, zmax=1, colorscale='RdBu', text=c.round(4).values, texttemplate='%{text}', colorbar=dict(title='Pearson r')))
        fig.update_layout(title='Operational Correlation Heatmap')
        return fig

    def furniture(self):
        t = self.data[self.data.Category.eq('Furniture')].groupby('Sub-Category').agg(Profit=('Profit','sum'), Discount=('Discount','mean')).reset_index()
        t['Discount'] *= 100
        fig = make_subplots(specs=[[{'secondary_y': True}]])
        fig.add_trace(go.Bar(x=t['Sub-Category'], y=t.Profit, name='Total Profit', marker_color=['#16A34A' if x>=0 else '#DC2626' for x in t.Profit]), secondary_y=False)
        fig.add_trace(go.Scatter(x=t['Sub-Category'], y=t.Discount, name='Average Discount', mode='lines+markers', line=dict(color='#EAB308',width=3)), secondary_y=True)
        fig.update_yaxes(title_text='Profit (USD)', secondary_y=False)
        fig.update_yaxes(title_text='Average Discount (%)', secondary_y=True)
        fig.update_layout(title='Discount and Profit by Furniture Sub-Category')
        return fig

    def cities(self):
        t = self.data.groupby(['City','State']).agg(Profit=('Profit','sum'), Discount=('Discount','mean'), Sales=('Sales','sum'), Items=('Profit','size')).reset_index()
        t['Discount'] *= 100
        t['Status'] = t.Profit.map(lambda x: 'Loss' if x<0 else 'Profit')
        fig = px.scatter(t, x='Discount', y='Profit', size='Sales', color='Status', hover_name='City', hover_data=['State','Items','Sales'], color_discrete_map={'Profit':'#16A34A','Loss':'#DC2626'}, title='Average Discount vs Total Profit by City', labels={'Discount':'Average Discount (%)','Profit':'Total Profit (USD)'})
        fig.add_hline(y=0, line_dash='dash')
        return fig
