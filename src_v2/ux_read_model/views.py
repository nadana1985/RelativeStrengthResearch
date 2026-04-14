"""
L6 VIEWS GENERATOR
Responsibilities:
- Transform L6 projection into time-indexed views (Year, Month, Day).
- Handles Top-N leaders logic.
- Returns JSON-ready data structures.
"""
import pandas as pd
import json

class ViewsGenerator:
    def __init__(self, l6_df: pd.DataFrame):
        self.df = l6_df.copy()
        self.df['date_dt'] = pd.to_datetime(self.df['date'])

    def get_day_view(self, target_date: str) -> dict:
        """Returns the full cross-sectional snapshot for a single day."""
        day_df = self.df[self.df['date'] == target_date].copy()
        if day_df.empty:
            return {"date": target_date, "assets": []}
            
        assets = day_df.to_dict('records')
        return {
            "date": target_date,
            "assets": assets
        }

    def get_month_view(self, year: int, month: int, top_n: int = 5) -> dict:
        """Returns the daily leaders (Top-N) for a specific month."""
        month_df = self.df[
            (self.df['date_dt'].dt.year == year) & 
            (self.df['date_dt'].dt.month == month)
        ].copy()
        
        if month_df.empty:
            return {"year": year, "month": month, "days": []}
            
        days = []
        for date, group in month_df.groupby('date', sort=True):
            # Top-N leaders by rank ASC
            leaders = group.sort_values('rank').head(top_n)
            days.append({
                "date": date,
                "leaders": leaders[['symbol', 'rank', 'dominance_percentile']].to_dict('records')
            })
            
        return {
            "year": year,
            "month": month,
            "days": days
        }

    def get_year_view(self, year: int, top_n: int = 5) -> dict:
        """
        Returns the monthly dominance aggregation for a year.
        Metric: mean_dominance = Average of the daily Top-N mean dominance values.
        """
        year_df = self.df[self.df['date_dt'].dt.year == year].copy()
        if year_df.empty:
            return {"year": year, "months": []}
            
        months = []
        # Group by month
        for month, m_group in year_df.groupby(year_df['date_dt'].dt.month, sort=True):
            # Calculate daily Top-N mean dominance for each day in the month
            daily_means = []
            for date, d_group in m_group.groupby('date'):
                top_doms = d_group.sort_values('rank').head(top_n)['dominance_percentile']
                daily_means.append(top_doms.mean())
            
            # Aggregate monthly mean from daily means
            mean_dom = sum(daily_means) / len(daily_means) if daily_means else 0.0
            
            # Top asset of the month (most frequent #1 rank)
            top_asset = m_group[m_group['rank'] == 1]['symbol'].mode().tolist()
            
            months.append({
                "month": int(month),
                "mean_dominance": float(mean_dom),
                "top_asset": top_asset[0] if top_asset else "N/A"
            })
            
        return {
            "year": year,
            "months": months
        }
