type StudentRuntimeStage = "home" | "learn" | "practice" | "tutor";

const PERSIAN_STEPS = ["۱", "۲", "۳", "۴"];

const stages: Array<{
  id: StudentRuntimeStage;
  href: string;
  label: string;
  shortLabel: string;
}> = [
  { id: "home", href: "/student", label: "خانهٔ یادگیری", shortLabel: "خانه" },
  { id: "learn", href: "/learn", label: "یادگیری", shortLabel: "یادگیری" },
  { id: "practice", href: "/practice", label: "تمرین", shortLabel: "تمرین" },
  { id: "tutor", href: "/tutor", label: "راهنمای آموزشی", shortLabel: "راهنما" },
];

export function StudentRuntimeNav({ current }: { current: StudentRuntimeStage }) {
  const currentIndex = stages.findIndex((stage) => stage.id === current);

  return (
    <nav
      aria-label="مسیر یادگیری دانش‌آموز"
      className="rounded-[22px] border border-slate-200/80 bg-white/95 p-2 shadow-[0_14px_45px_rgba(15,23,42,0.06)] backdrop-blur"
    >
      <div className="grid grid-cols-4 gap-1.5">
        {stages.map((stage, index) => {
          const active = stage.id === current;
          const complete = index < currentIndex;

          return (
            <a
              key={stage.id}
              href={stage.href}
              aria-current={active ? "page" : undefined}
              className={`group flex min-h-12 items-center justify-center gap-2 rounded-2xl px-2 text-center text-xs font-extrabold transition sm:text-sm ${
                active
                  ? "bg-slate-950 text-white shadow-sm"
                  : "text-slate-600 hover:bg-slate-50 hover:text-slate-950"
              }`}
            >
              <span
                aria-hidden="true"
                className={`grid h-6 w-6 shrink-0 place-items-center rounded-full text-[11px] ${
                  active
                    ? "bg-white/15 text-white"
                    : complete
                      ? "bg-emerald-100 text-emerald-700"
                      : "bg-slate-100 text-slate-500"
                }`}
              >
                {complete ? "✓" : PERSIAN_STEPS[index]}
              </span>
              <span className="hidden sm:inline">{stage.label}</span>
              <span className="sm:hidden">{stage.shortLabel}</span>
            </a>
          );
        })}
      </div>
    </nav>
  );
}
