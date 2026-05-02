import { useEffect, useRef, useState } from 'react';
import Sidebar from './components/Sidebar';
import Dashboard from './components/Dashboard';
import HistoryPanel from './components/HistoryPanel';
import ReportsPanel from './components/ReportsPanel';
import SettingsPanel from './components/SettingsPanel';
import {
  checkHealth,
  clearAnalysisRecords,
  getAnalysisRecords,
  saveAnalysisRecord,
} from './services/apiClient';
import {
  loadHistoryRecords,
  loadSettings,
  saveHistoryRecords,
  saveSettings,
} from './services/storage';
import './index.css';

const DEFAULT_SETTINGS = {
  apiBaseUrl: 'http://localhost:8000',
  sampleRate: 128,
  modelName: 'mock-emotion-v1',
};

function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [backendStatus, setBackendStatus] = useState('checking');
  const [historyRecords, setHistoryRecords] = useState(loadHistoryRecords);
  const [selectedHistoryId, setSelectedHistoryId] = useState(null);
  const [settings, setSettings] = useState(() => loadSettings(DEFAULT_SETTINGS));
  const loadedRemoteHistoryUrls = useRef(new Set());

  useEffect(() => {
    saveHistoryRecords(historyRecords);
  }, [historyRecords]);

  useEffect(() => {
    saveSettings(settings);
  }, [settings]);

  useEffect(() => {
    let isMounted = true;

    const checkBackendStatus = async () => {
      setBackendStatus('checking');
      try {
        const isHealthy = await checkHealth(settings.apiBaseUrl);
        if (!isMounted) return;
        setBackendStatus(isHealthy ? 'online' : 'offline');
      } catch {
        if (!isMounted) return;
        setBackendStatus('offline');
      }
    };

    checkBackendStatus();
    const intervalId = window.setInterval(checkBackendStatus, 15000);

    return () => {
      isMounted = false;
      window.clearInterval(intervalId);
    };
  }, [settings.apiBaseUrl]);

  useEffect(() => {
    if (backendStatus !== 'online' || loadedRemoteHistoryUrls.current.has(settings.apiBaseUrl)) {
      return;
    }

    let isMounted = true;
    loadedRemoteHistoryUrls.current.add(settings.apiBaseUrl);

    const loadRemoteHistory = async () => {
      try {
        const payload = await getAnalysisRecords(settings.apiBaseUrl);
        if (!isMounted) return;
        const records = payload.records || [];
        if (records.length > 0) {
          setHistoryRecords(records);
          setSelectedHistoryId((currentId) => currentId || records[0]?.id || null);
        }
      } catch (error) {
        console.warn('Failed to load remote analysis records:', error);
      }
    };

    loadRemoteHistory();

    return () => {
      isMounted = false;
    };
  }, [backendStatus, settings.apiBaseUrl]);

  const handleAnalysisComplete = (record) => {
    setHistoryRecords((currentRecords) => [record, ...currentRecords]);
    setSelectedHistoryId(record.id);

    if (backendStatus === 'online') {
      saveAnalysisRecord(settings.apiBaseUrl, record).catch((error) => {
        console.warn('Failed to save remote analysis record:', error);
      });
    }
  };

  const handleClearRecords = () => {
    setHistoryRecords([]);
    setSelectedHistoryId(null);

    if (backendStatus === 'online') {
      clearAnalysisRecords(settings.apiBaseUrl).catch((error) => {
        console.warn('Failed to clear remote analysis records:', error);
      });
    }
  };

  return (
    <div className="app-container">
      <Sidebar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        backendStatus={backendStatus}
      />
      <main className="main-content">
        {/* Later we can replace these tab switches with a real router. */}
        {activeTab === 'dashboard' && (
          <Dashboard
            backendStatus={backendStatus}
            settings={settings}
            onAnalysisComplete={handleAnalysisComplete}
          />
        )}
        {activeTab === 'history' && (
          <HistoryPanel
            records={historyRecords}
            selectedRecordId={selectedHistoryId}
            onSelectRecord={setSelectedHistoryId}
            onClearRecords={handleClearRecords}
            onBackToDashboard={() => setActiveTab('dashboard')}
          />
        )}
        {activeTab === 'reports' && (
          <ReportsPanel
            apiBaseUrl={settings.apiBaseUrl}
            backendStatus={backendStatus}
          />
        )}
        {activeTab === 'settings' && (
          <SettingsPanel
            settings={settings}
            backendStatus={backendStatus}
            onSaveSettings={setSettings}
          />
        )}
      </main>
    </div>
  );
}

export default App;
