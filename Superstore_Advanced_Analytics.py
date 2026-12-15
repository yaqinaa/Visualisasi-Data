import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

class SuperstoreAdvancedAnalytics:
    def __init__(self, df):
        self.df = df.copy()

    def summary(self, keys):
        s = self.df.groupby(keys, as_index=False).agg(Sales=('Sales','sum'), Profit=('Profit','sum'), Orders=('Order ID','nunique'), Avg_Discount=('Discount','mean'))
        s['Margin'] = s.Profit.div(s.Sales.where(s.Sales.ne(0))) * 100
        return s

    def horizontal(self, s, label, value, title, axis, percent=False, loss=False):
        s = s.sort_values(value, ascending=not loss)
        # Largest loss at top; otherwise highest value at top.
        vals = s[value]
        colors = ['#E74C3C' if loss or v < 0 else '#2ECC71' for v in vals]
        fmt = '%{x:.2f}%' if percent else '$%{x:,.2f}'
        fig = go.Figure(go.Bar(x=vals, y=s[label], orientation='h', marker_color=colors,
            text=vals, texttemplate=fmt.replace('x:', 'text:'), textposition='outside', cliponaxis=False,
            customdata=s[['Sales','Profit','Margin','Orders']].to_numpy(),
            hovertemplate='%{y}<br>Sales: $%{customdata[0]:,.2f}<br>Net profit: $%{customdata[1]:,.2f}<br>Margin: %{customdata[2]:.2f}%<br>Orders: %{customdata[3]}<extra></extra>'))
        fig.update_layout(title=title, xaxis_title=axis, height=max(430, 32*len(s)+130), template='plotly_white', margin=dict(l=100,r=100,t=80,b=50))
        fig.update_xaxes(zeroline=True, ticksuffix='%' if percent else None, tickprefix=None if percent else '$')
        if s.empty: fig.add_annotation(text='No matching data',showarrow=False,xref='paper',yref='paper',x=.5,y=.5)
        return fig

    def net_loss_by_state(self):
        s=self.summary('State'); s=s[s.Profit.lt(0)].copy(); s['Net_Loss']=-s.Profit
        # positive magnitude, largest displayed at top
        return self.horizontal(s,'State','Net_Loss','Net Loss by State','Net Loss (USD)',loss=True).update_yaxes(autorange='reversed')

    def profit_by_subcategory(self):
        return self.horizontal(self.summary('Sub-Category'),'Sub-Category','Profit','Profit & Net Loss by Sub-Category','Net Profit (USD)')

    def top_loss_customers(self):
        s=self.summary(['Customer ID','Customer Name']); s=s[s.Profit.lt(0)].nsmallest(10,'Profit').copy(); s['Net_Loss']=-s.Profit
        s['Customer']=s['Customer Name']+' ('+s['Customer ID']+')'
        return self.horizontal(s,'Customer','Net_Loss','Top 10 Customers with Net Loss','Net Loss (USD)',loss=True).update_yaxes(autorange='reversed')

    def region_performance(self):
        s=self.summary('Region').sort_values('Margin',ascending=False)
        fig=make_subplots(specs=[[{'secondary_y':True}]])
        for col,color in [('Sales','#1B2631'),('Profit','#2ECC71')]:
            fig.add_trace(go.Bar(x=s.Region,y=s[col],name='Total '+col,marker_color=color,hovertemplate='$%{y:,.2f}<extra></extra>'),secondary_y=False)
        fig.add_trace(go.Scatter(x=s.Region,y=s.Margin,name='Profit Margin',mode='lines+markers+text',text=s.Margin,texttemplate='%{text:.2f}%',textposition='top center',line=dict(color='#D4A000',width=3),hovertemplate='%{y:.2f}%<extra></extra>'),secondary_y=True)
        fig.update_layout(title='Profit Margin & Performance by Region',barmode='group',height=500,template='plotly_white',legend=dict(orientation='h'))
        fig.update_yaxes(title_text='Amount (USD)',secondary_y=False,tickprefix='$');fig.update_yaxes(title_text='Profit Margin (%)',secondary_y=True,ticksuffix='%',showgrid=False)
        return fig

    def margin_by_state(self):
        return self.horizontal(self.summary('State'),'State','Margin','Profit Margin by State','Profit Margin (%)',percent=True)

    def monthly_seasonality(self):
        d=self.df.copy();d['Month']=pd.to_datetime(d['Order Date'],errors='coerce').dt.month
        s=d.groupby('Month')[['Sales','Profit']].sum().reindex(range(1,13))
        months=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
        fig=go.Figure()
        for col,color in [('Sales','#1B2631'),('Profit','#2ECC71')]:
            fig.add_trace(go.Scatter(x=months,y=s[col],name='Total '+col,mode='lines+markers',line=dict(color=color,width=3),hovertemplate='$%{y:,.2f}<extra></extra>'))
        fig.update_layout(title='Monthly Sales & Profit Seasonality',xaxis_title='Month (all selected years)',yaxis_title='Amount (USD)',height=500,template='plotly_white',legend=dict(orientation='h'),hovermode='x unified')
        fig.update_yaxes(tickprefix='$');return fig

    def shipping_preference(self):
        s=self.df.groupby('Ship Mode',as_index=False).agg(Orders=('Order ID','nunique')).sort_values('Orders',ascending=False)
        fig=go.Figure(go.Pie(labels=s['Ship Mode'],values=s.Orders,hole=.5,textinfo='label+percent',marker=dict(colors=['#FFD700','#1B2631','#3498DB','#2ECC71']),hovertemplate='%{label}<br>Orders: %{value:,}<br>Share: %{percent}<extra></extra>'))
        fig.update_layout(title='Most Preferred Shipping Method',height=500,template='plotly_white',annotations=[dict(text=f'{s.Orders.sum():,}<br>Orders',x=.5,y=.5,showarrow=False)])
        return fig
