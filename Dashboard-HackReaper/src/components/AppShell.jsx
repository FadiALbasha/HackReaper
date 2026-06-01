import {
  Activity,
  BarChart3,
  Bug,
  FileText,
  Home,
  Network,
  Settings,
  ShieldCheck,
} from "lucide-react"

const navItems = [
  {
    id: "overview",
    label: "Overview",
    icon: Home,
  },
  {
    id: "honeynet",
    label: "Honeynets",
    icon: Network,
  },
  {
    id: "incidents",
    label: "Incidents",
    icon: Bug,
  },
  {
    id: "analytics",
    label: "Analytics",
    icon: BarChart3,
  },
  {
    id: "reports",
    label: "Reports",
    icon: FileText,
    disabled: true,
  },
  {
    id: "settings",
    label: "Settings",
    icon: Settings,
    disabled: true,
  },
]

function AppShell({
  activePage,
  onPageChange,
  pageTitle,
  pageDescription,
  lastRefresh,
  showHeader = true,
  children,
}) {
  return (
    <main className="min-h-screen bg-slate-950 text-slate-100">
      <div className="flex min-h-screen items-start">
        <aside className="sticky top-0 hidden h-fit w-60 shrink-0 border-r border-slate-800 bg-slate-950/95 px-3 py-6 lg:block">
          <div className="mb-8">
            <h1 className="text-2xl font-black tracking-[0.08em] text-white">
              HackReaper
            </h1>
            <p className="mt-1 text-[10px] font-medium uppercase tracking-[0.08em] text-slate-500">
              Threat Intelligence Platform
            </p>
          </div>

          <nav className="space-y-2">
            {navItems.map((item, index) => {
              const Icon = item.icon
              const isActive = activePage === item.id
              const isFutureItem = item.disabled

              return (
                <button
                  key={item.id}
                  type="button"
                  disabled={isFutureItem}
                  onClick={() => !isFutureItem && onPageChange(item.id)}
                  className={`flex w-full items-center justify-between gap-3 rounded-2xl border px-3 py-3 text-left text-sm font-medium transition ${
                    isActive
                      ? "border-cyan-400/40 bg-cyan-400/10 text-cyan-300 shadow-[0_0_28px_rgba(34,211,238,0.12)]"
                      : isFutureItem
                        ? "cursor-not-allowed border-transparent text-slate-600"
                        : "border-transparent text-slate-400 hover:border-slate-800 hover:bg-slate-900 hover:text-slate-200"
                  } ${index === 4 ? "mt-6" : ""}`}
                >
                  <span className="flex items-center gap-3">
                    <Icon size={18} />
                    {item.label}
                  </span>

                  {isFutureItem && (
                    <span className="rounded-full border border-slate-800 px-2 py-0.5 text-[10px] uppercase tracking-[0.12em] text-slate-600">
                      Soon
                    </span>
                  )}
                </button>
              )
            })}
          </nav>

          <div className="mt-[6cm] space-y-4">
            <div className="rounded-2xl border border-emerald-400/20 bg-emerald-400/10 p-4">
              <div className="flex items-center gap-2 text-emerald-300">
                <ShieldCheck size={18} />
                <p className="text-sm font-semibold">System Online</p>
              </div>
              <p className="mt-2 text-xs leading-relaxed text-slate-500">
                Honeynet sensors and dashboard interface are operational.
              </p>
            </div>

            <div className="rounded-2xl border border-slate-800 bg-slate-900/60 p-4">
              <div className="flex items-center gap-2 text-slate-400">
                <Activity size={16} />
                <p className="text-xs uppercase tracking-[0.22em]">
                  Last Refresh
                </p>
              </div>
              <p className="mt-2 font-mono text-sm text-slate-300">
                {lastRefresh.toLocaleTimeString()}
              </p>
            </div>
          </div>
        </aside>

        <section className="min-w-0 flex-1 px-4 py-6 sm:px-6 lg:px-8">
          {showHeader && (
          <header className="mb-3 rounded-xl border border-slate-800 bg-slate-900/70 px-4 py-2 shadow-lg shadow-slate-950/20">
            <div className="flex flex-col gap-4 xl:flex-row xl:items-end xl:justify-between">
              <div>
                <p className="text-[9px] font-bold uppercase tracking-[0.35em] text-cyan-400">
                  HackReaper
                </p>
                <h2 className="mt-3 text-3xl font-bold tracking-tight text-slate-50 md:text-4xl">
                  {pageTitle}
                </h2>
                <p className="mt-3 max-w-3xl text-sm leading-relaxed text-slate-400">
                  {pageDescription}
                </p>
              </div>

              <div className="flex flex-wrap gap-2 lg:hidden">
                {navItems.map((item) => {
                  const isActive = activePage === item.id

                  return (
                    <button
                      key={item.id}
                      type="button"
                      disabled={item.disabled}
                      onClick={() => !item.disabled && onPageChange(item.id)}
                      className={`rounded-xl border px-3 py-2 text-xs font-semibold transition ${
                        isActive
                          ? "border-cyan-400/40 bg-cyan-400/10 text-cyan-300"
                          : item.disabled
                            ? "cursor-not-allowed border-slate-800 bg-slate-950 text-slate-700"
                            : "border-slate-700 bg-slate-950 text-slate-400"
                      }`}
                    >
                      {item.label}
                    </button>
                  )
                })}
              </div>
            </div>
          </header>
          )}

          {children}
        </section>
      </div>
    </main>
  )
}

export default AppShell
