const HISTORY_STORAGE_KEY = 'neurosense.historyRecords';
const SETTINGS_STORAGE_KEY = 'neurosense.settings';

const loadJsonFromStorage = (key, fallback) => {
  try {
    const savedValue = window.localStorage.getItem(key);
    return savedValue ? JSON.parse(savedValue) : fallback;
  } catch {
    return fallback;
  }
};

const saveJsonToStorage = (key, value) => {
  window.localStorage.setItem(key, JSON.stringify(value));
};

export const loadHistoryRecords = () => loadJsonFromStorage(HISTORY_STORAGE_KEY, []);

export const saveHistoryRecords = (records) => {
  saveJsonToStorage(HISTORY_STORAGE_KEY, records);
};

export const loadSettings = (defaultSettings) => ({
  ...defaultSettings,
  ...loadJsonFromStorage(SETTINGS_STORAGE_KEY, {}),
});

export const saveSettings = (settings) => {
  saveJsonToStorage(SETTINGS_STORAGE_KEY, settings);
};
