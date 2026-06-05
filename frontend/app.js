(function () {
  "use strict";

  const API_BASE = "/api";
  let currentPool = "limited";
  let currentItemType = "character";
  let statsData = null;

  // ========== DOM Elements ==========
  const elements = {
    // Tab switching
    tabBtns: document.querySelectorAll(".tab-btn"),
    tabContents: document.querySelectorAll(".tab-content"),

    // Upload tab
    poolBtns: document.querySelectorAll(".pool-btn"),
    uploadBox: document.getElementById("upload-box"),
    fileInput: document.getElementById("file-input"),
    fileList: document.getElementById("file-list"),
    jsonInput: document.getElementById("json-input"),
    jsonStatus: document.getElementById("json-status"),
    uploadBtn: document.getElementById("upload-btn"),
    clearBtn: document.getElementById("clear-btn"),
    uploadProgress: document.getElementById("upload-progress"),
    progressFill: document.getElementById("progress-fill"),
    progressText: document.getElementById("progress-text"),
    uploadStatus: document.getElementById("upload-status"),
    recordsDisplay: document.getElementById("records-display"),
    recordsList: document.getElementById("records-list"),
    exportBtn: document.getElementById("export-btn"),

    // Stats tab
    statsPoolTabs: document.querySelectorAll(".pool-tab"),
    statsItemTabs: document.querySelectorAll(".item-tab"),
    statsJsonInput: document.getElementById("stats-json-input"),
    poolTabs: document.getElementById("pool-tabs"),
    statsContent: document.getElementById("stats-content"),
    statsEmpty: document.getElementById("stats-empty"),
    totalPulls: document.getElementById("total-pulls"),
    goldCount: document.getElementById("gold-count"),
    purpleCount: document.getElementById("purple-count"),
    grayCount: document.getElementById("gray-count"),
    characterGrid: document.getElementById("character-grid"),
    weaponGrid: document.getElementById("weapon-grid"),
    characterList: document.getElementById("character-list"),
    weaponList: document.getElementById("weapon-list"),
    rankingTable: document.getElementById("ranking-table")
  };

  let selectedFiles = [];

  // ========== Event Listeners ==========
  function initEventListeners() {
    // Tab navigation
    elements.tabBtns.forEach(btn => {
      btn.addEventListener("click", () => switchTab(btn.dataset.tab));
    });

    // Pool selection
    elements.poolBtns.forEach(btn => {
      btn.addEventListener("click", () => selectPool(btn.dataset.pool));
    });

    // File upload
    elements.uploadBox.addEventListener("click", () => elements.fileInput.click());
    elements.uploadBox.addEventListener("dragover", (e) => {
      e.preventDefault();
      elements.uploadBox.classList.add("dragover");
    });
    elements.uploadBox.addEventListener("dragleave", () => {
      elements.uploadBox.classList.remove("dragover");
    });
    elements.uploadBox.addEventListener("drop", (e) => {
      e.preventDefault();
      elements.uploadBox.classList.remove("dragover");
      handleFileSelect(e.dataTransfer.files);
    });
    elements.fileInput.addEventListener("change", (e) => handleFileSelect(e.target.files));

    // JSON upload
    elements.jsonInput.addEventListener("change", handleJsonUpload);

    // Upload actions
    elements.uploadBtn.addEventListener("click", processImages);
    elements.clearBtn.addEventListener("click", clearSession);
    elements.exportBtn.addEventListener("click", exportJson);

    // Stats
    elements.statsJsonInput.addEventListener("change", handleStatsJsonImport);
    elements.statsPoolTabs.forEach(tab => {
      tab.addEventListener("click", () => switchStatsPool(tab.dataset.statsPool));
    });
    elements.statsItemTabs.forEach(tab => {
      tab.addEventListener("click", () => switchItemType(tab.dataset.itemType));
    });
  }

  // ========== Tab Switching ==========
  function switchTab(tabName) {
    elements.tabBtns.forEach(btn => btn.classList.toggle("active", btn.dataset.tab === tabName));
    elements.tabContents.forEach(content => {
      content.classList.toggle("active", content.id === `${tabName}-tab`);
    });
  }

  // ========== Pool Selection ==========
  function selectPool(pool) {
    currentPool = pool;
    elements.poolBtns.forEach(btn => {
      btn.classList.toggle("active", btn.dataset.pool === pool);
    });
  }

  // ========== File Handling ==========
  function handleFileSelect(files) {
    selectedFiles = Array.from(files).filter(f => /\.(png|jpg|jpeg|bmp)$/i.test(f.name));
    updateFileList();
    elements.uploadBtn.disabled = selectedFiles.length === 0;
  }

  function updateFileList() {
    elements.fileList.innerHTML = selectedFiles
      .map(f => `<div class="file-item">📄 ${f.name}</div>`)
      .join("");
  }

  async function handleJsonUpload(e) {
    const file = e.target.files[0];
    if (!file) return;

    try {
      const text = await file.text();
      const formData = new FormData();
      formData.append("file", file);

      const response = await fetch(`${API_BASE}/append-json?pool_type=${currentPool}`, {
        method: "POST",
        body: formData
      });

      const result = await response.json();
      if (result.success) {
        showStatus("success", `成功！合并 ${result.total_records} 条记录`);
        elements.jsonStatus.textContent = `已加载：${result.total_records} 条记录`;
        updateRecordsDisplay();
      }
    } catch (error) {
      showStatus("error", `导入失败: ${error.message}`);
    }
  }

  // ========== Image Processing ==========
  async function processImages() {
    if (selectedFiles.length === 0) {
      showStatus("error", "请先选择图片");
      return;
    }

    elements.uploadBtn.disabled = true;
    elements.uploadProgress.hidden = false;

    try {
      const formData = new FormData();
      selectedFiles.forEach(f => formData.append("files", f));

      const response = await fetch(
        `${API_BASE}/upload?pool_type=${currentPool}`,
        { method: "POST", body: formData }
      );

      if (!response.ok) throw new Error("Upload failed");
      const result = await response.json();

      if (result.success) {
        showStatus("success", `✅ 成功提取 ${result.records_count} 条记录！`);
        selectedFiles = [];
        updateFileList();
        await updateRecordsDisplay();
      } else {
        showStatus("error", result.message);
      }
    } catch (error) {
      showStatus("error", `处理失败: ${error.message}`);
    } finally {
      elements.uploadBtn.disabled = false;
      elements.uploadProgress.hidden = true;
    }
  }

  async function updateRecordsDisplay() {
    try {
      const response = await fetch(`${API_BASE}/export`);
      const result = await response.json();

      if (result.success && result.data) {
        const poolData = result.data[currentPool];
        if (poolData && poolData.records.length > 0) {
          elements.recordsDisplay.hidden = false;
          elements.recordsList.innerHTML = poolData.records
            .slice(-10)
            .map(r => `
              <div class="record-item">
                <span>
                  <span class="record-name">${r.name}</span>
                  <span class="record-rarity ${r.rarity}">${r.rarity.toUpperCase()}</span>
                </span>
                <span>${r.timestamp}</span>
              </div>
            `)
            .join("");
        }
      }
    } catch (error) {
      console.error("Failed to update records:", error);
    }
  }

  // ========== Session Management ==========
  async function clearSession() {
    if (!confirm("确定要清空当前卡池的所有数据吗？")) return;

    try {
      await fetch(`${API_BASE}/clear-session?pool_type=${currentPool}`, {
        method: "POST"
      });

      selectedFiles = [];
      updateFileList();
      elements.recordsList.innerHTML = "";
      elements.recordsDisplay.hidden = true;
      elements.uploadBtn.disabled = true;
      showStatus("success", "✅ 已清空");
    } catch (error) {
      showStatus("error", `清空失败: ${error.message}`);
    }
  }

  // ========== Export ==========
  async function exportJson() {
    try {
      const response = await fetch(`${API_BASE}/export`);
      const result = await response.json();

      if (result.success && result.data) {
        const jsonString = JSON.stringify(result.data, null, 2);
        const blob = new Blob([jsonString], { type: "application/json" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `gacha_record_${new Date().toISOString().split("T")[0]}.json`;
        a.click();
        URL.revokeObjectURL(url);
        showStatus("success", "✅ JSON 导出成功！");
      }
    } catch (error) {
      showStatus("error", `导出失败: ${error.message}`);
    }
  }

  // ========== Stats Processing ==========
  async function handleStatsJsonImport(e) {
    const file = e.target.files[0];
    if (!file) return;

    try {
      const text = await file.text();
      const data = JSON.parse(text);
      statsData = data;
      renderStats();
      elements.poolTabs.hidden = false;
      elements.statsContent.hidden = false;
      elements.statsEmpty.hidden = true;
    } catch (error) {
      showStatus("error", `导入失败: ${error.message}`);
    }
  }

  function switchStatsPool(pool) {
    currentPool = pool;
    elements.statsPoolTabs.forEach(tab => {
      tab.classList.toggle("active", tab.dataset.statsPool === pool);
    });
    renderStats();
  }

  function switchItemType(type) {
    currentItemType = type;
    elements.statsItemTabs.forEach(tab => {
      tab.classList.toggle("active", tab.dataset.itemType === type);
    });
    elements.characterGrid.hidden = type !== "character";
    elements.weaponGrid.hidden = type !== "weapon";
    renderItemGrid();
  }

  function renderStats() {
    if (!statsData) return;

    const poolData = statsData[currentPool];
    if (!poolData) return;

    const records = poolData.records || [];
    const gold = records.filter(r => r.rarity === "gold").length;
    const purple = records.filter(r => r.rarity === "purple").length;
    const gray = records.filter(r => r.rarity === "gray").length;

    elements.totalPulls.textContent = records.length;
    elements.goldCount.textContent = gold;
    elements.purpleCount.textContent = purple;
    elements.grayCount.textContent = gray;

    renderCharts(records);
    renderItemGrid(records);
    renderRankingTable(records);
  }

  function renderCharts(records) {
    // Rarity distribution chart
    const rarities = {
      gold: records.filter(r => r.rarity === "gold").length,
      purple: records.filter(r => r.rarity === "purple").length,
      gray: records.filter(r => r.rarity === "gray").length
    };

    const rarityCtx = document.getElementById("rarity-chart");
    if (rarityCtx) {
      // Simple canvas rendering (basic implementation)
      const ctx = rarityCtx.getContext("2d");
      ctx.clearRect(0, 0, rarityCtx.width, rarityCtx.height);
      ctx.font = "14px sans-serif";
      ctx.fillText(`金色: ${rarities.gold}`, 20, 30);
      ctx.fillText(`紫色: ${rarities.purple}`, 20, 60);
      ctx.fillText(`灰色: ${rarities.gray}`, 20, 90);
    }

    // Trend chart (pull count over time)
    const trendCtx = document.getElementById("trend-chart");
    if (trendCtx) {
      const ctx = trendCtx.getContext("2d");
      ctx.clearRect(0, 0, trendCtx.width, trendCtx.height);
      ctx.font = "14px sans-serif";
      ctx.fillText(`总抽数: ${records.length}`, 20, 30);
      ctx.fillText(`平均稀有度: ${(rarities.gold / records.length * 100).toFixed(1)}%`, 20, 60);
    }
  }

  function renderItemGrid(records = []) {
    if (!records.length) {
      records = statsData ? statsData[currentPool]?.records || [] : [];
    }

    const characters = records.filter(r => r.item_type === "character");
    const weapons = records.filter(r => r.item_type === "weapon");

    // Count items
    const charCounts = countItems(characters);
    const weaponCounts = countItems(weapons);

    renderItemCards(elements.characterList, charCounts);
    renderItemCards(elements.weaponList, weaponCounts);
  }

  function countItems(records) {
    const counts = {};
    records.forEach(r => {
      counts[r.name] = (counts[r.name] || 0) + 1;
    });
    return counts;
  }

  function renderItemCards(container, counts) {
    const sorted = Object.entries(counts)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 12);

    container.innerHTML = sorted
      .map(([name, count]) => `
        <div class="item-card">
          <div class="item-image">
            ${name}
          </div>
          <div class="item-name">${name}</div>
          <div class="item-count">× ${count}</div>
        </div>
      `)
      .join("");
  }

  function renderRankingTable(records = []) {
    if (!records.length) {
      records = statsData ? statsData[currentPool]?.records || [] : [];
    }

    const sorted = records
      .sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp))
      .slice(0, 50);

    const html = `
      <table>
        <thead>
          <tr>
            <th>时间</th>
            <th>物品</th>
            <th>稀有度</th>
            <th>类型</th>
          </tr>
        </thead>
        <tbody>
          ${sorted
            .map(r => `
              <tr>
                <td>${r.timestamp}</td>
                <td>${r.name}</td>
                <td><span class="record-rarity ${r.rarity}">${r.rarity.toUpperCase()}</span></td>
                <td>${r.item_type === "character" ? "角色" : "武器"}</td>
              </tr>
            `)
            .join("")}
        </tbody>
      </table>
    `;

    elements.rankingTable.innerHTML = html;
  }

  // ========== UI Helpers ==========
  function showStatus(type, message) {
    elements.uploadStatus.className = `status-message ${type}`;
    elements.uploadStatus.textContent = message;
    if (type === "success") {
      setTimeout(() => {
        elements.uploadStatus.textContent = "";
      }, 5000);
    }
  }

  // ========== Initialize ==========
  function init() {
    initEventListeners();
    console.log("✅ Gacha Record App Initialized");
  }

  init();
})();
