class CoffeeJournalPanel extends HTMLElement {
  set hass(hass) {
    this._hass = hass;
    if (!this._root) this._init();
    this._render();
  }
  get hass() { return this._hass; }

  _init() {
    this._root = this.attachShadow({ mode: "open" });
    this._root.innerHTML = `
      <style>
        :host{display:block;padding:16px}
        .card{background:var(--card-background-color,#fff);border-radius:12px;padding:16px;margin-bottom:16px;box-shadow:0 1px 3px rgba(0,0,0,.12)}
        h2{margin:0 0 12px;font-size:18px}
        label{display:block;margin:8px 0 4px;font-size:13px;color:var(--secondary-text-color,#666)}
        input,select,textarea{width:100%;padding:8px;border:1px solid var(--divider-color,#ddd);border-radius:8px;background:var(--card-background-color,#fff);color:var(--primary-text-color,#000);box-sizing:border-box;font-size:14px}
        textarea{min-height:60px;resize:vertical}
        button{margin-top:12px;padding:10px 16px;border:none;border-radius:8px;background:var(--primary-color,#03a9f4);color:#fff;font-size:14px;cursor:pointer}
        button:disabled{opacity:.6}
        pre{white-space:pre-wrap;word-break:break-word;font-family:inherit;margin:0;font-size:14px}
        .empty{color:var(--secondary-text-color,#999);font-style:italic}
        .grid{display:grid;grid-template-columns:1fr 1fr;gap:0 12px}
      </style>
      <div class="card"><h2>☕ Приготовление кофе</h2>
        <form id="f">
          <label>Название зерна</label><input name="bean" required>
          <label>Способ приготовления</label>
          <select name="method"><option>V60</option><option>Espresso</option><option>AeroPress</option><option>Turka</option><option>French Press</option><option>Chemex</option></select>
          <label>Помол</label><input name="grind">
          <div class="grid">
            <div><label>Зерно (г)</label><input name="beans" type="number" step="0.1" min="0" max="100" required></div>
            <div><label>Вода (г)</label><input name="water" type="number" step="1" min="0" max="1000" required></div>
          </div>
          <label>Комментарий</label><textarea name="comment"></textarea>
          <button type="submit" id="save">Сохранить рецепт</button>
        </form>
      </div>
      <div class="card"><h2>Последний рецепт</h2><div id="last" class="empty">Ещё нет рецептов</div></div>
      <div class="card"><h2>📖 Журнал рецептов</h2><pre id="journal" class="empty">Журнал пуст</pre></div>`;
    this._root.querySelector("#f").addEventListener("submit", (e) => this._save(e));
    this._loadJournal();
  }

  _render() {
    if (!this._hass || !this._root) return;
    const st = this._hass.states["sensor.coffee_last_recipe"];
    const el = this._root.querySelector("#last");
    if (st && st.state && !["unknown", "unavailable"].includes(st.state)) {
      el.textContent = st.state; el.classList.remove("empty");
    } else { el.textContent = "Ещё нет рецептов"; el.classList.add("empty"); }
  }

  async _save(e) {
    e.preventDefault();
    const btn = this._root.querySelector("#save");
    btn.disabled = true; btn.textContent = "Сохраняю…";
    const fd = new FormData(e.target);
    const data = {
      bean: fd.get("bean") || "Unknown", method: fd.get("method") || "V60",
      grind: fd.get("grind") || "", beans: parseFloat(fd.get("beans")) || 0,
      water: parseFloat(fd.get("water")) || 0, comment: fd.get("comment") || "",
    };
    try {
      await this._hass.callApi("POST", "services/coffee_journal/save_recipe", data);
      e.target.reset();
      await this._loadJournal(); this._render();
    } catch (err) { alert("Ошибка: " + err.message); }
    finally { btn.disabled = false; btn.textContent = "Сохранить рецепт"; }
  }

  async _loadJournal() {
    try {
      const st = await this._hass.callApi("GET", "states/sensor.coffee_journal");
      const el = this._root.querySelector("#journal");
      if (st && st.state && st.state !== "unknown") { el.textContent = st.state; el.classList.remove("empty"); }
    } catch (err) { /* ignore */ }
  }
}
customElements.define("coffee-journal-panel", CoffeeJournalPanel);