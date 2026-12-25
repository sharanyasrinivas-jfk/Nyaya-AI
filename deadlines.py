"""Key dates under s.138/142 NI Act. Research aid only: verify with a lawyer."""
import calendar
from datetime import date, timedelta


def add_months(d, n):
    y, m = divmod(d.month - 1 + n, 12)
    y, m = d.year + y, m + 1
    return date(y, m, min(d.day, calendar.monthrange(y, m)[1]))


def timeline(cheque, presented, informed, notice_sent=None, notice_received=None):
    out, warn = {}, []
    if presented < cheque or informed < presented:
        raise ValueError("Dates are out of order")
    if presented > add_months(cheque, 3):
        warn.append("Cheque appears to have been presented after 3 months (stale).")
    out["send_notice_by"] = informed + timedelta(days=30)
    if notice_sent:
        if notice_sent < informed:
            raise ValueError("Notice cannot precede the bank's information")
        if notice_sent > out["send_notice_by"]:
            warn.append("Notice appears to be late.")
    if notice_received:
        if not notice_sent or notice_received < notice_sent:
            raise ValueError("Give a sent date on or before the received date")
        out["payment_due_by"] = notice_received + timedelta(days=15)
        out["earliest_filing"] = notice_received + timedelta(days=16)
        out["file_complaint_by"] = add_months(out["earliest_filing"], 1)
    return out, warn


def status(day, today=None):
    left = (day - (today or date.today())).days
    if left < 0:
        return f"{-left} day(s) ago"
    return "today" if left == 0 else f"in {left} day(s)"


BASIS = {
    "send_notice_by": ("NI Act s.138, proviso (b)", "30 days after the bank's information was received"),
    "payment_due_by": ("NI Act s.138, proviso (c)", "15 days after the notice was received"),
    "earliest_filing": ("NI Act ss.138(c), 142(1)(b)", "day after the payment period ends, if unpaid"),
    "file_complaint_by": ("NI Act s.142(1)(b)", "one month from the cause of action; delay may be condoned"),
}
ASSUMPTIONS = ["Entered dates are correct and the notice was validly served",
               "The cheque amount remains unpaid",
               "Court holidays are not considered"]


def explain(dates):
    return [{"step": k, "date": v.isoformat(), "basis": BASIS[k][0], "rule": BASIS[k][1]}
            for k, v in dates.items()]
