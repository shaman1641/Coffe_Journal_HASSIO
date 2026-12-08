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
        :host{display:block;padding:16px;max-width:1200px;margin:0 auto}
        .main-grid{display:grid;grid-template-columns:1fr;gap:16px}
        @media (min-width: 768px){.main-grid{grid-template-columns:1fr 1fr}}
        .card{background:var(--card-background-color,#fff);border-radius:12px;padding:16px;margin-bottom:16px;box-shadow:0 1px 3px rgba(0,0,0,.12)}
        h2{margin:0 0 12px;font-size:18px}
        label{display:block;margin:8px 0 4px;font-size:13px;color:var(--secondary-text-color,#666)}
        input,select,textarea{width:100%;padding:8px;border:1px solid var(--divider-color,#ddd);border-radius:8px;background:var(--card-background-color,#fff);color:var(--primary-text-color,#000);box-sizing:border-box;font-size:14px}
        textarea{min-height:60px;resize:vertical}
        button{margin-top:12px;padding:10px 16px;border:none;border-radius:8px;background:var(--primary-color,#03a9f4);color:#fff;font-size:14px;cursor:pointer}
        button:disabled{opacity:.6;cursor:default}
        pre{white-space:pre-wrap;word-break:break-word;font-family:inherit;margin:0;font-size:14px;max-height:60vh;overflow:auto}
        .empty{color:var(--secondary-text-color,#999);font-style:italic}
        .grid{display:grid;grid-template-columns:1fr 1fr;gap:0 12px}
        .err{color:var(--error-color,#db4437);font-size:13px;margin-top:8px}
        .path{color:var(--secondary-text-color,#999);font-size:12px;margin-bottom:8px}
        
        /* Стили для поиска, фильтров и статистики */
        .filters{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:12px}
        .stats-box{background:var(--primary-color,#03a9f4);color:#fff;padding:12px;border-radius:8px;margin-bottom:12px;text-align:center;font-weight:bold;font-size:16px}
        .stats-box .sub{font-size:12px;font-weight:normal;opacity:0.9;margin-top:4px}
        .search-results{margin-top:12px;max-height:400px;overflow-y:auto;border:1px solid var(--divider-color,#ddd);border-radius:8px;padding:8px;background:var(--card-background-color,#fff)}
        .search-results.empty{text-align:center;padding:20px}
        .recipe-item{border-bottom:1px solid var(--divider-color,#ddd);padding:12px 8px;cursor:pointer;transition:background .2s}
        .recipe-item:last-child{border-bottom:none}
        .recipe-item:hover{background:var(--secondary-background-color,#f5f5f5)}
        .recipe-item h4{margin:0 0 4px 0;font-size:15px;color:var(--primary-text-color,#000)}
        .recipe-item .meta{font-size:13px;color:var(--secondary-text-color,#666);margin-bottom:4px}
        .recipe-item .comment{font-size:13px;color:var(--primary-text-color,#000);font-style:italic;margin-top:4px}
      </style>
      <div class="main-grid">
        <div class="card"><h2>☕ Приготовление кофе</h2>
          <form id="f">
            <label>Название зерна</label><input name="bean" required>
            <label>Способ приготовления</label>
            <select name="method"></select>
            <label>Помол</label><input name="grind">
            <div class="grid">
              <div><label>Зерно (г)</label><input name="beans" type="number" step="0.1" min="0" max="1000" required></div>
              <div><label>Вода (г)</label><input name="water" type="number" step="1" min="0" max="5000" required></div>
            </div>
            <label>Комментарий</label><textarea name="comment"></textarea>
            <div class="err" id="err"></div>
            <button type="submit" id="save">Сохранить рецепт</button>
          </form>
        </div>
        <div class="card"><h2>🔍 Поиск и статистика</h2>
          <div class="stats-box" id="statsBox" style="display:none;">
            <div id="statsText">Средняя пропорция: 1:0.0</div>
            <div class="sub" id="statsCount">Найдено записей: 0</div>
          </div>
          <div class="filters">
            <div>
              <label>Зерно</label>
              <select id="filterBean"><option value="">Все зерна</option></select>
            </div>
            <div>
              <label>Способ</label>
              <select id="filterMethod"><option value="">Все способы</option></select>
            </div>
          </div>
          <label>Текстовый поиск (комментарий, название)</label>
          <input type="text" id="searchInput" placeholder="Например: халва или капельная">
          <div id="searchResults" class="search-results empty">Введите запрос или выберите фильтр</div>
        </div>
      </div>
      <div class="card"><h2>Последний рецепт</h2><div id="last" class="empty">Ещё нет рецептов</div></div>
      <div class="card"><h2>📖 Журнал рецептов</h2><div class="path" id="jpath"></div><pre id="journal" class="empty">Журнал пуст</pre></div>`;
    
    this._root.querySelector("#f").addEventListener("submit", (e) => this._save(e));
    
    // Привязываем обработчик ко всем трем элементам фильтрации
    this._root.querySelector("#searchInput").addEventListener("input", () => this._applyFilters());
    this._root.querySelector("#filterBean").addEventListener("change", () => this._applyFilters());
    this._root.querySelector("#filterMethod").addEventListener("change", () => this._applyFilters());
    
    this._loadSettings();
    this._loadJournal();
  }

  _render() {
    if (!this._hass || !this._root) return;
    const st = this._hass.states["sensor.coffee_last_recipe"];
    const el = this._root.querySelector("#last");
    if (st && st.state && !["unknown", "unavailable"].includes(st.state)) {
      el.textContent = st.state;
      el.classList.remove("empty");
    } else {
      el.textContent = "Ещё нет рецептов";
      el.classList.add("empty");
    }
  }

  async _save(e) {
    e.preventDefault();
    const form = this._root.querySelector("#f");
    const btn = this._root.querySelector("#save");
    const err = this._root.querySelector("#err");
    err.textContent = "";
    btn.disabled = true;
    btn.textContent = "Сохраняю…";
    const fd = new FormData(form);
    const data = {
      bean: fd.get("bean") || "Unknown",
      method: fd.get("method") || "V60",
      grind: fd.get("grind") || "",
      beans: parseFloat(fd.get("beans")) || 0,
      water: parseFloat(fd.get("water")) || 0,
      comment: fd.get("comment") || "",
    };
    try {
      await this._hass.callApi("POST", "services/coffee_journal/save_recipe", data);
      form.reset();
      await this._loadJournal();
      this._render();
    } catch (ex) {
      const msg = ex.message || (typeof ex === "object" ? JSON.stringify(ex) : String(ex));
      err.textContent = "Ошибка: " + msg;
    } finally {
      btn.disabled = false;
      btn.textContent = "Сохранить рецепт";
    }
  }

  async _loadSettings() {
    let methods = ["V60", "Espresso", "AeroPress", "Turka", "French Press", "Chemex", "Кофеварка капельная"];
    let path = "/config/coffee_journal.md";
    try {
      const st = await this._hass.callApi("GET", "states/sensor.coffee_journal_settings");
      if (st && st.attributes && Array.isArray(st.attributes.methods)) {
        methods = st.attributes.methods;
        if (st.state) path = st.state;
      }
    } catch (e) { /* fallback */ }
    const sel = this._root.querySelector("[name=method]");
    sel.innerHTML = methods.map(m => `<option>${m}</option>`).join("");
    this._root.querySelector("#jpath").textContent = "Файл: " + path;
  }

  async _loadJournal() {
    try {
      const st = await this._hass.callApi("GET", "states/sensor.coffee_journal");
      const el = this._root.querySelector("#journal");
      const text = (st && st.attributes && st.attributes.journal) ? st.attributes.journal : null;
      this._journalText = text || "Журнал пуст";
      
      if (this._journalText && this._journalText !== "Журнал пуст") {
        el.textContent = this._journalText;
        el.classList.remove("empty");
      } else {
        el.textContent = "Журнал пуст";
        el.classList.add("empty");
      }
      
      this._parsedJournal = this._parseJournal(this._journalText);
      this._populateFilters();
      this._applyFilters(); // Применяем фильтры сразу после загрузки (покажет все или отфильтрованное)
    } catch (e) {
      console.error("Failed to load journal:", e);
    }
  }

  _parseJournal(journalText) {
    if (!journalText || journalText === "Журнал пуст") return [];
    const rawEntries = journalText.split(/\n---+\n?/);
    const entries = [];
    for (let raw of rawEntries) {
      raw = raw.trim();
      if (!raw) continue;
      raw = raw.replace(/^#\s*Coffee\s*Journal\s*\n*/i, '').trim();
      if (!raw) continue;

      const lines = raw.split('\n').map(l => l.trim()).filter(l => l);
      if (lines.length === 0) continue;

      const headerMatch = lines[0].match(/^###\s+(.*?)\s+\|\s+(.*)$/);
      const date = headerMatch ? headerMatch[1] : '';
      const bean = headerMatch ? headerMatch[2] : '';

      const methodMatch = lines[1] ? lines[1].match(/^\*\*(.*?)\*\*\s+\|\s+Помол:\s*(.*)$/) : null;
      const method = methodMatch ? methodMatch[1] : '';
      const grind = methodMatch ? methodMatch[2] : '';

      const ratioLine = lines[2] || '';
      
      // Извлекаем граммы для точного расчета статистики
      const weightMatch = ratioLine.match(/Зерно:\s*([0-9.]+).*?Вода:\s*([0-9.]+)/);
      const beansGrams = weightMatch ? parseFloat(weightMatch[1]) : 0;
      const waterGrams = weightMatch ? parseFloat(weightMatch[2]) : 0;

      let filterLine = '';
      let commentLine = '';
      
      const commentStartIdx = lines.findIndex(l => l.startsWith('💬'));
      if (commentStartIdx !== -1) {
        filterLine = lines[commentStartIdx].replace('💬', '').trim();
        commentLine = lines.slice(commentStartIdx + 1).join('\n');
      } else {
        commentLine = lines.slice(2).join('\n');
      }

      entries.push({
        raw: raw,
        date,
        bean,
        method,
        grind,
        ratioLine,
        beansGrams,
        waterGrams,
        filterLine,
        comment: commentLine
      });
    }
    return entries.reverse(); // Новые сверху
  }

  _populateFilters() {
    if (!this._parsedJournal || this._parsedJournal.length === 0) return;
    
    const uniqueBeans = [...new Set(this._parsedJournal.map(e => e.bean))].sort();
    const uniqueMethods = [...new Set(this._parsedJournal.map(e => e.method))].sort();
    
    const beanSelect = this._root.querySelector("#filterBean");
    const methodSelect = this._root.querySelector("#filterMethod");
    
    // Сохраняем текущий выбор, если он есть
    const currentBean = beanSelect.value;
    const currentMethod = methodSelect.value;
    
    beanSelect.innerHTML = '<option value="">Все зерна</option>' + 
      uniqueBeans.map(b => `<option value="${b}">${b}</option>`).join("");
      
    methodSelect.innerHTML = '<option value="">Все способы</option>' + 
      uniqueMethods.map(m => `<option value="${m}">${m}</option>`).join("");
      
    // Восстанавливаем выбор, если он все еще существует в списке
    if (currentBean && uniqueBeans.includes(currentBean)) beanSelect.value = currentBean;
    if (currentMethod && uniqueMethods.includes(currentMethod)) methodSelect.value = currentMethod;
  }

  _applyFilters() {
    const query = this._root.querySelector("#searchInput").value.toLowerCase().trim();
    const beanFilter = this._root.querySelector("#filterBean").value;
    const methodFilter = this._root.querySelector("#filterMethod").value;
    
    const filtered = this._parsedJournal.filter(entry => {
      const matchText = !query || entry.raw.toLowerCase().includes(query);
      const matchBean = !beanFilter || entry.bean === beanFilter;
      const matchMethod = !methodFilter || entry.method === methodFilter;
      return matchText && matchBean && matchMethod;
    });

    this._renderResults(filtered);
    this._renderStats(filtered);
  }

  _renderResults(filtered) {
    const resultsContainer = this._root.querySelector("#searchResults");
    if (filtered.length === 0) {
      resultsContainer.innerHTML = '<div class="empty">Ничего не найдено</div>';
      return;
    }

    resultsContainer.innerHTML = filtered.map(entry => `
      <div class="recipe-item">
        <h4>${entry.bean}</h4>
        <div class="meta">${entry.date} | ${entry.method} | Помол: ${entry.grind}</div>
        <div class="meta">${entry.ratioLine}</div>
        ${entry.filterLine ? `<div class="meta">💬 ${entry.filterLine}</div>` : ''}
        ${entry.comment ? `<div class="comment">${entry.comment}</div>` : ''}
      </div>
    `).join('');
  }

  _renderStats(filtered) {
    const statsBox = this._root.querySelector("#statsBox");
    if (filtered.length === 0) {
      statsBox.style.display = "none";
      return;
    }

    let totalRatio = 0;
    let validCount = 0;
    
    filtered.forEach(entry => {
      if (entry.beansGrams > 0 && entry.waterGrams > 0) {
        totalRatio += (entry.waterGrams / entry.beansGrams);
        validCount++;
      }
    });

    const avgRatio = validCount > 0 ? (totalRatio / validCount).toFixed(1) : "N/A";
    
    this._root.querySelector("#statsText").textContent = `Средняя пропорция: 1:${avgRatio}`;
    this._root.querySelector("#statsCount").textContent = `Найдено записей: ${filtered.length} (в расчете: ${validCount})`;
    statsBox.style.display = "block";
  }
}
customElements.define("coffee-journal-panel", CoffeeJournalPanel);