const pillars = [
  "تشخیص ضعف مفهومی",
  "نقشه مهارت و پیش‌نیاز",
  "تمرین تطبیقی",
  "معلم هوشمند سقراطی",
  "هوشمندی برای معلم"
];

export default function Home() {
  return (
    <main className="mx-auto flex min-h-screen max-w-5xl flex-col justify-center gap-10 px-6 py-16">
      <section className="space-y-5">
        <p className="text-sm font-medium">M0 · Product Foundation</p>
        <h1 className="text-4xl font-bold tracking-tight sm:text-6xl">
          AI Learning Twin
        </h1>
        <p className="max-w-3xl text-lg leading-9">
          یک سیستم یادگیری تطبیقی فارسی‌محور که می‌فهمد دانش‌آموز چه چیزی را
          بلد است، کجا سوءبرداشت دارد و قدم بعدی یادگیری او چیست.
        </p>
      </section>

      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {pillars.map((pillar) => (
          <article key={pillar} className="rounded-2xl border bg-white p-5">
            <h2 className="font-semibold">{pillar}</h2>
          </article>
        ))}
      </section>

      <p className="text-sm">
        شروع محصول: ریاضی پایه هشتم · منابع رسمی فقط برای هم‌ترازی، نه بازنشر.
      </p>
    </main>
  );
}
