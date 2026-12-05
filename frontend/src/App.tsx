import { Link, Navigate, Route, Routes, useLocation } from "react-router-dom";
import Disclaimer from "./components/Disclaimer";
import Header from "./components/Header";
import CheckPage from "./pages/CheckPage";
import ImpactPage from "./pages/ImpactPage";
import { t } from "./strings";

export default function App() {
  const onImpact = useLocation().pathname === "/impact";
  return (
    <div className="mx-auto flex min-h-dvh max-w-[480px] flex-col">
      <Header />
      <main className="flex-1 px-4">
        <Routes>
          <Route path="/" element={<CheckPage />} />
          <Route path="/impact" element={<ImpactPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
      <footer className="space-y-3 px-4 pb-28 pt-8 text-center">
        <Disclaimer />
        <Link to={onImpact ? "/" : "/impact"} className="inline-block min-h-11 py-2 text-sm font-semibold text-brand underline">
          {onImpact ? t.back : t.impact}
        </Link>
      </footer>
    </div>
  );
}
