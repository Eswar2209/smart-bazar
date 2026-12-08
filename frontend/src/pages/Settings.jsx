import { useApp } from "../App.jsx";

export default function Settings() {
  const { theme, setThemeMode, customAccent, setAccentColor } = useApp();

  return (
    <div className="settings-page">
      <h1>Settings</h1>
      <section className="card">
        <h2>Appearance</h2>
        <p className="muted">Choose a light or dark look, or customize the accent color.</p>
        <div className="setting-options" role="group" aria-label="Theme">
          {[["light", "Light"], ["dark", "Dark"], ["custom", "Custom color"]].map(([value, label]) => (
            <button key={value} type="button" className={`chip ${theme === value ? "on" : ""}`} aria-pressed={theme === value} onClick={() => setThemeMode(value)}>{label}</button>
          ))}
        </div>
        {theme === "custom" && (
          <label className="color-setting">
            Accent color
            <input type="color" value={customAccent} onChange={(e) => setAccentColor(e.target.value)} />
            <span className="muted small">{customAccent}</span>
          </label>
        )}
      </section>

    </div>
  );
}
