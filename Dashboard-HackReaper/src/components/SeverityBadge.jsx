const severityStyles = {
  Critical: "border-red-400/40 bg-red-400/10 text-red-300",
  High: "border-red-400/40 bg-red-400/10 text-red-300",
  Medium: "border-amber-400/40 bg-amber-400/10 text-amber-300",
  Low: "border-cyan-400/40 bg-cyan-400/10 text-cyan-300",
  Unknown: "border-slate-500/40 bg-slate-500/10 text-slate-300",
}

function SeverityBadge({ severity }) {
  const classes = severityStyles[severity] || severityStyles.Unknown

  return (
    <span className={`rounded-full border px-3 py-1 text-xs font-medium ${classes}`}>
      {severity}
    </span>
  )
}

export default SeverityBadge
