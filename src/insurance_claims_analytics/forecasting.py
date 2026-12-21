"""Simple trend forecasting from monthly claim history."""
from .utils import money, mean

class ForecastEngine:
    def __init__(self, analytics):
        self.analytics=analytics
    def monthly_series(self):
        trend=self.analytics.monthly_trend()
        return [(month,row["count"],row["claimed"]) for month,row in trend.items()]
    def moving_average(self, values, window=3):
        if not values:
            return []
        out=[]
        for i in range(len(values)):
            chunk=values[max(0,i-window+1):i+1]
            out.append(round(mean(chunk),2))
        return out
    def linear_trend(self, values):
        """Least-squares slope/intercept for a numeric series."""
        n=len(values)
        if n<2:
            return {"slope":0.0,"intercept":float(values[0]) if values else 0.0}
        xs=list(range(n)); x_mean=mean(xs); y_mean=mean(values)
        denom=sum((x-x_mean)**2 for x in xs)
        slope=sum((x-x_mean)*(y-y_mean) for x,y in zip(xs,values))/denom if denom else 0.0
        return {"slope":round(slope,4),"intercept":round(y_mean-slope*x_mean,4)}
    def forecast_next_months(self, months=3):
        series=self.monthly_series()
        counts=[row[1] for row in series]
        claimed=[row[2] for row in series]
        count_trend=self.linear_trend(counts)
        amount_trend=self.linear_trend(claimed)
        out=[]
        for step in range(1,int(months)+1):
            x=len(counts)-1+step
            out.append({
                "period_offset":step,
                "forecast_claims":max(0,round(count_trend["intercept"]+count_trend["slope"]*x,2)),
                "forecast_claimed":money(max(0,amount_trend["intercept"]+amount_trend["slope"]*x)),
            })
        return out
    def growth_rate(self):
        series=self.monthly_series()
        if len(series)<2 or series[0][2]==0:
            return 0.0
        return round((series[-1][2]-series[0][2])/series[0][2],4)
