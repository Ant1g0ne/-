import { useState } from 'react';
import './SettingsPanel.css';

const MODEL_OPTIONS = [
  {
    name: 'mock-emotion-v1',
    label: '演示 fallback 模型',
    description: '适合上传任意小型 CSV 示例数据，使用启发式规则生成流程演示结果。',
  },
  {
    name: 'deap_valence_random_forest',
    label: 'DEAP Valence RandomForest',
    description: '基于完整 DEAP 数据训练的效价二分类模型。要求输入特征与训练特征兼容，否则会自动 fallback。',
  },
  {
    name: 'deap_arousal_random_forest',
    label: 'DEAP Arousal RandomForest',
    description: '基于完整 DEAP 数据训练的唤醒度二分类模型。要求输入特征与训练特征兼容，否则会自动 fallback。',
  },
];

const SettingsPanel = ({ settings, backendStatus, onSaveSettings }) => {
  const [draft, setDraft] = useState(settings);
  const [savedMessage, setSavedMessage] = useState('');
  const selectedModel = MODEL_OPTIONS.find((option) => option.name === draft.modelName);

  const handleChange = (field, value) => {
    setDraft((currentDraft) => ({
      ...currentDraft,
      [field]: field === 'sampleRate' ? Number(value) : value,
    }));
    setSavedMessage('');
  };

  const handleSubmit = (event) => {
    event.preventDefault();
    onSaveSettings({
      apiBaseUrl: draft.apiBaseUrl.replace(/\/$/, ''),
      sampleRate: Number.isFinite(draft.sampleRate) ? draft.sampleRate : 128,
      modelName: draft.modelName.trim() || 'mock-emotion-v1',
    });
    setSavedMessage('设置已保存，新的分析请求会使用这些参数。');
  };

  return (
    <div className="settings-panel animate-fade-in">
      <header className="settings-header">
        <p className="eyebrow">Settings</p>
        <h1>系统设置</h1>
        <p>配置后端接口、采样率和模型名称。当前设置会影响后续上传和分析请求。</p>
      </header>

      <form className="settings-card glass-panel" onSubmit={handleSubmit}>
        <div className="settings-status-row">
          <div>
            <span>后端连接状态</span>
            <strong>{backendStatus === 'online' ? '已连接' : backendStatus === 'checking' ? '检测中' : '未连接'}</strong>
          </div>
          <span className={`settings-status-dot status-${backendStatus}`}></span>
        </div>

        <div className="settings-field">
          <label htmlFor="api-base-url">后端接口地址</label>
          <input
            id="api-base-url"
            type="url"
            value={draft.apiBaseUrl}
            onChange={(event) => handleChange('apiBaseUrl', event.target.value)}
            placeholder="http://localhost:8000"
          />
          <small>前端会用这个地址访问 `/api/health`、`/api/upload` 和 `/api/analyze`。</small>
        </div>

        <div className="settings-field">
          <label htmlFor="sample-rate">采样率（Hz）</label>
          <input
            id="sample-rate"
            min="1"
            type="number"
            value={draft.sampleRate}
            onChange={(event) => handleChange('sampleRate', event.target.value)}
          />
          <small>当前模拟分析接口会把该采样率写入分析摘要。</small>
        </div>

        <div className="settings-field">
          <label htmlFor="model-name">模型名称</label>
          <select
            id="model-name"
            value={draft.modelName}
            onChange={(event) => handleChange('modelName', event.target.value)}
          >
            {MODEL_OPTIONS.map((option) => (
              <option key={option.name} value={option.name}>
                {option.label}
              </option>
            ))}
          </select>
          <small>
            {selectedModel?.description || '自定义模型名称会传给后端；若找不到对应模型文件，将自动使用 fallback。'}
          </small>
          <div className="model-option-grid">
            {MODEL_OPTIONS.map((option) => (
              <button
                className={`model-option-card ${draft.modelName === option.name ? 'active' : ''}`}
                key={option.name}
                type="button"
                onClick={() => handleChange('modelName', option.name)}
              >
                <span>{option.label}</span>
                <strong>{option.name}</strong>
                <small>{option.description}</small>
              </button>
            ))}
          </div>
        </div>

        <div className="settings-actions">
          <button type="submit">保存设置</button>
          {savedMessage && <p>{savedMessage}</p>}
        </div>
      </form>
    </div>
  );
};

export default SettingsPanel;
