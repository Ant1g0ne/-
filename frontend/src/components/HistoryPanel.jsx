import './HistoryPanel.css';

const formatTime = (value) => {
  if (!value) return '-';
  return new Intl.DateTimeFormat('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  }).format(new Date(value));
};

const HistoryPanel = ({
  records,
  selectedRecordId,
  onSelectRecord,
  onClearRecords,
  onBackToDashboard,
}) => {
  const selectedRecord = records.find((record) => record.id === selectedRecordId) || records[0];

  if (records.length === 0) {
    return (
      <div className="history-empty animate-fade-in glass-panel">
        <div>
          <p className="eyebrow">History</p>
          <h2>暂无历史分析记录</h2>
          <p>完成一次情感分析后，结果会自动出现在这里，方便回看文件摘要和模型解释。</p>
          <button type="button" onClick={onBackToDashboard}>返回分析面板</button>
        </div>
      </div>
    );
  }

  return (
    <div className="history-panel animate-fade-in">
      <header className="history-header">
        <div>
          <p className="eyebrow">History</p>
          <h1>分析记录</h1>
          <p>当前已保存 {records.length} 条分析结果，后端可用时会同步持久化。</p>
        </div>
        <div className="history-header-actions">
          <button type="button" onClick={onBackToDashboard}>继续分析</button>
          <button className="danger" type="button" onClick={onClearRecords}>清空记录</button>
        </div>
      </header>

      <div className="history-layout">
        <section className="history-list glass-panel">
          {records.map((record) => (
            <button
              className={`history-item ${selectedRecord?.id === record.id ? 'active' : ''}`}
              key={record.id}
              type="button"
              onClick={() => onSelectRecord(record.id)}
            >
              <span>{formatTime(record.createdAt)}</span>
              <strong>{record.uploadResult.file_name}</strong>
              <small>{record.analysisResult.emotion} · {Math.round(record.analysisResult.confidence * 100)}%</small>
            </button>
          ))}
        </section>

        {selectedRecord && (
          <section className="history-detail glass-panel">
            <div className="history-detail-head">
              <div>
                <h2>{selectedRecord.uploadResult.file_name}</h2>
                <p>{formatTime(selectedRecord.createdAt)}</p>
              </div>
              <span>{Math.round(selectedRecord.analysisResult.confidence * 100)}%</span>
            </div>

            <div className="history-summary-card">
              <span>情感类别</span>
              <strong>{selectedRecord.analysisResult.emotion}</strong>
              <p>{selectedRecord.analysisResult.summary}</p>
            </div>

            <div className="history-metrics">
              <div>
                <span>数据规模</span>
                <strong>{selectedRecord.uploadResult.row_count ?? 0} 行 / {selectedRecord.uploadResult.column_count ?? '-'} 列</strong>
              </div>
              <div>
                <span>检测通道</span>
                <strong>{selectedRecord.uploadResult.eeg_check?.channel_count ?? 0}</strong>
              </div>
              <div>
                <span>文件类型</span>
                <strong>{selectedRecord.uploadResult.file_type}</strong>
              </div>
              <div>
                <span>采样率</span>
                <strong>{selectedRecord.settingsSnapshot?.sampleRate ?? '-'} Hz</strong>
              </div>
              <div>
                <span>模型名称</span>
                <strong>{selectedRecord.settingsSnapshot?.modelName ?? '-'}</strong>
              </div>
            </div>

            <div className="history-explain-grid">
              <div>
                <h3>关键特征</h3>
                {selectedRecord.analysisResult.top_features.map((item) => (
                  <p key={item.name}>
                    <span>{item.name}</span>
                    <strong>{Math.round(item.importance * 100)}%</strong>
                  </p>
                ))}
              </div>
              <div>
                <h3>通道贡献</h3>
                {selectedRecord.analysisResult.channel_contributions.map((item) => (
                  <p key={item.channel}>
                    <span>{item.channel}</span>
                    <strong>{Math.round(item.contribution * 100)}%</strong>
                  </p>
                ))}
              </div>
            </div>
          </section>
        )}
      </div>
    </div>
  );
};

export default HistoryPanel;
