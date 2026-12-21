"""Human-readable reporting in Markdown, plain text, and HTML."""
import html, json

class ReportBuilder:
    def __init__(self, analytics, metrics=None):
        self.analytics=analytics; self.metrics=metrics
    def _table(self, title, grouped):
        lines=[f"## {title}","","| Key | Count | Claimed | Approved |","|---|---:|---:|---:|"]
        for key,row in grouped.items():
            lines.append(f"| {key} | {row['count']} | {row['claimed']:.2f} | {row['approved']:.2f} |")
        if not grouped:
            lines.append("| (none) | 0 | 0.00 | 0.00 |")
        lines.append("")
        return lines
    def markdown(self, title="Insurance Claims Analytics Report"):
        s=self.analytics.summary()
        lines=[f"# {title}","",f"- Policyholders: {s['policyholders']}",f"- Policies: {s['policies']} (active {s['active_policies']})",
               f"- Claims: {s['claims']} (open {s['open_claims']})",f"- Total claimed: {s['total_claimed']:.2f}",
               f"- Total approved: {s['total_approved']:.2f}",f"- Total premium (active): {s['total_premium']:.2f}",
               f"- Average claim: {s['avg_claimed']:.2f}",f"- Median claim: {s['median_claimed']:.2f}",
               f"- Loss ratio: {s['loss_ratio']}",f"- Approval rate: {s['approval_rate_pct']}%",
               f"- Denial rate: {s['denial_rate_pct']}%",f"- Average fraud score: {s['avg_fraud_score']}",""]
        lines+=self._table("Claims by status",self.analytics.by_status())
        lines+=self._table("Claims by type",self.analytics.by_type())
        lines+=self._table("Claims by region",self.analytics.by_region())
        lines+=["## Monthly trend","","| Month | Count | Claimed | Approved |","|---|---:|---:|---:|"]
        for month,row in self.analytics.monthly_trend().items():
            lines.append(f"| {month} | {row['count']} | {row['claimed']:.2f} | {row['approved']:.2f} |")
        lines+=["","## Fraud distribution",""]
        for band,count in self.analytics.fraud_distribution().items():
            lines.append(f"- {band}: {count}")
        lines.append("")
        return "\n".join(lines)
    def text(self, title="Insurance Claims Analytics Report"):
        md=self.markdown(title)
        return md.replace("# ","").replace("## ","").replace("|"," ")
    def html(self, title="Insurance Claims Analytics Report"):
        s=self.analytics.summary()
        rows="".join(f"<tr><td>{html.escape(str(k))}</td><td>{html.escape(str(v))}</td></tr>" for k,v in s.items())
        return ("<!DOCTYPE html>\n<html><head><meta charset='utf-8'>"
                f"<title>{html.escape(title)}</title></head><body>"
                f"<h1>{html.escape(title)}</h1><table>{rows}</table></body></html>\n")
    def json_report(self):
        payload={"summary":self.analytics.summary(),"by_status":self.analytics.by_status(),
                 "by_type":self.analytics.by_type(),"by_region":self.analytics.by_region(),
                 "monthly_trend":self.analytics.monthly_trend(),
                 "fraud_distribution":self.analytics.fraud_distribution()}
        if self.metrics:
            payload["kpis"]=self.metrics.kpis()
        return json.dumps(payload,indent=2,sort_keys=True)
