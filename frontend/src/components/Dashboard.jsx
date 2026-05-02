import { useState } from 'react';
import { analyzeEegFile, uploadEegFile } from '../services/apiClient';
import { exportAnalysisJson, exportAnalysisMarkdown } from '../services/reportExport';
import ChatPanel from './ChatPanel';
import './Dashboard.css';

const formatFileSize = (bytes = 0) => {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`;
};

const SAMPLE_EEG_CSV = `time,F3,F4,C3,C4,O1,O2
0.00,12.4,11.8,8.2,8.6,6.1,6.4
0.01,12.8,12.0,8.5,8.9,6.3,6.5
0.02,13.1,12.4,8.7,9.1,6.4,6.7
0.03,12.7,12.1,8.4,8.8,6.2,6.5
0.04,13.0,12.5,8.8,9.0,6.5,6.8`;

const Dashboard = ({ backendStatus, settings, onAnalysisComplete }) => {
  const [isDragging, setIsDragging] = useState(false);
  const [file, setFile] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [result, setResult] = useState(null);
  const [analysisResult, setAnalysisResult] = useState(null);
  const [errorMsg, setErrorMsg] = useState('');

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = () => {
    setIsDragging(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setFile(e.dataTransfer.files[0]);
      setResult(null);
      setAnalysisResult(null);
    }
  };

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      setResult(null);
      setAnalysisResult(null);
    }
  };

  const uploadFile = async (targetFile) => {
    if (backendStatus === 'offline') {
      setErrorMsg('后端未连接，请先启动 FastAPI 服务。');
      return;
    }

    setIsUploading(true);
    setErrorMsg('');
    setResult(null);
    setAnalysisResult(null);

    try {
      const data = await uploadEegFile(settings.apiBaseUrl, targetFile);
      setResult(data);
      return data;
    } catch (error) {
      console.error('Error uploading file:', error);
      setErrorMsg('上传失败，请检查后端服务是否已经启动。');
      return null;
    } finally {
      setIsUploading(false);
    }
  };

  const handleUpload = async () => {
    if (!file) return;
    await uploadFile(file);
  };

  const handleUseSampleData = async () => {
    const sampleFile = new File([SAMPLE_EEG_CSV], 'sample_eeg.csv', { type: 'text/csv' });
    setFile(sampleFile);
    await uploadFile(sampleFile);
  };

  const handleAnalyze = async () => {
    if (!file) return;

    const uploadResult = result || await uploadFile(file);
    if (!uploadResult) return;

    setIsAnalyzing(true);
    setErrorMsg('');

    try {
      const data = await analyzeEegFile(settings.apiBaseUrl, {
        file_name: uploadResult.file_name,
        sample_rate: settings.sampleRate,
        channels: uploadResult.eeg_check?.detected_channels || [],
        model_name: settings.modelName,
      });
      setAnalysisResult(data);
      onAnalysisComplete?.({
        id: globalThis.crypto?.randomUUID?.() || `${Date.now()}-${uploadResult.file_name}`,
        createdAt: new Date().toISOString(),
        settingsSnapshot: settings,
        uploadResult,
        analysisResult: data,
      });
    } catch (error) {
      console.error('Error analyzing file:', error);
      setErrorMsg('情感分析失败，请检查后端分析接口是否正常。');
    } finally {
      setIsAnalyzing(false);
    }
  };

  const eegCheck = result?.eeg_check;
  const featureSummary = analysisResult?.feature_summary;
  const channelFeatureRows = featureSummary?.channel_features?.slice(0, 5) || [];
  const previewColumns = Array.isArray(result?.columns) ? result.columns.slice(0, 6) : [];
  const previewRows = Array.isArray(result?.preview) ? result.preview.slice(0, 5) : [];
  const bandContributions = analysisResult?.band_contributions || [
    { band: 'Alpha', contribution: result ? 0.85 : 0 },
    { band: 'Beta', contribution: result ? 0.6 : 0 },
    { band: 'Gamma', contribution: result ? 0.3 : 0 },
  ];

  return (
    <div className="dashboard animate-fade-in">
      <header className="dashboard-header">
        <div>
          <h1 className="greeting">你好，研究员</h1>
          <p className="subtitle">上传脑电波数据文件，开始情感可解释性分析。</p>
        </div>
      </header>

      <div className="dashboard-grid">
        <div className="upload-card glass-panel">
          <h3>数据导入</h3>
          <div
            className={`drop-zone ${isDragging ? 'dragging' : ''}`}
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
            onDrop={handleDrop}
          >
            <div className="upload-icon">EEG</div>
            <p>拖拽 EEG 数据文件到此处，或</p>
            <label className="upload-btn">
              浏览文件
              <input type="file" hidden accept=".csv,.edf,.set" onChange={handleFileChange} />
            </label>
            <button className="sample-btn" type="button" onClick={handleUseSampleData}>
              加载示例数据
            </button>
            {file && <p className="file-name">已选择：{file.name}</p>}
          </div>

          {errorMsg && <p className="error-message">{errorMsg}</p>}

          <button
            className={`analyze-btn ${isUploading ? 'loading' : ''}`}
            onClick={handleUpload}
            disabled={!file || isUploading || backendStatus === 'checking'}
          >
            {isUploading ? '正在上传并解析数据...' : '上传并解析文件'}
          </button>

          <button
            className={`secondary-action-btn ${isAnalyzing ? 'loading' : ''}`}
            onClick={handleAnalyze}
            disabled={!file || isUploading || isAnalyzing || backendStatus === 'checking'}
          >
            {isAnalyzing ? '正在运行情感分析...' : '运行情感分析'}
          </button>
        </div>

        <div className="results-card glass-panel">
          <h3>实时分析结果</h3>
          {result ? (
            <div className="result-container">
              {analysisResult && (
                <section className="result-section analysis-result">
                  <div className="result-section-header">
                    <h4>情感分析</h4>
                    <span className="success-pill">分析完成</span>
                  </div>
                  <div className="emotion-panel">
                    <div>
                      <span>情感类别</span>
                      <strong>{analysisResult.emotion}</strong>
                    </div>
                    <div>
                      <span>置信度</span>
                      <strong>{Math.round(analysisResult.confidence * 100)}%</strong>
                    </div>
                    <div>
                      <span>模型名称</span>
                      <strong>{analysisResult.model_name || settings.modelName}</strong>
                    </div>
                    <div>
                      <span>模型来源</span>
                      <strong>{analysisResult.model_source || 'unknown'}</strong>
                    </div>
                  </div>
                  <p className="analysis-summary">{analysisResult.summary}</p>
                  {analysisResult.model_message && (
                    <p className="model-message">{analysisResult.model_message}</p>
                  )}
                  <div className="export-actions">
                    <button
                      type="button"
                      onClick={() => exportAnalysisMarkdown({ uploadResult: result, analysisResult, settings })}
                    >
                      导出 Markdown
                    </button>
                    <button
                      type="button"
                      onClick={() => exportAnalysisJson({ uploadResult: result, analysisResult, settings })}
                    >
                      导出 JSON
                    </button>
                  </div>
                </section>
              )}

              {featureSummary && (
                <section className="result-section feature-summary-section">
                  <div className="result-section-header">
                    <h4>特征提取概览</h4>
                    <span className="success-pill">已提取</span>
                  </div>
                  <div className="metric-grid">
                    <div className="metric-card">
                      <span>有效通道</span>
                      <strong>{featureSummary.channel_count}</strong>
                    </div>
                    <div className="metric-card">
                      <span>估算时长</span>
                      <strong>{featureSummary.duration_seconds} 秒</strong>
                    </div>
                    <div className="metric-card">
                      <span>采样率</span>
                      <strong>{featureSummary.sample_rate} Hz</strong>
                    </div>
                    <div className="metric-card">
                      <span>有效行数</span>
                      <strong>{featureSummary.row_count}</strong>
                    </div>
                  </div>

                  {featureSummary.quality_notes?.length > 0 && (
                    <ul className="reason-list">
                      {featureSummary.quality_notes.map((note) => (
                        <li key={note}>{note}</li>
                      ))}
                    </ul>
                  )}

                  {channelFeatureRows.length > 0 && (
                    <div className="preview-table-wrap compact-feature-table">
                      <table className="preview-table">
                        <thead>
                          <tr>
                            <th>通道</th>
                            <th>均值</th>
                            <th>标准差</th>
                            <th>RMS</th>
                            <th>峰峰值</th>
                          </tr>
                        </thead>
                        <tbody>
                          {channelFeatureRows.map((item) => (
                            <tr key={item.channel}>
                              <td>{item.channel}</td>
                              <td>{Number(item.mean).toFixed(2)}</td>
                              <td>{Number(item.std).toFixed(2)}</td>
                              <td>{Number(item.rms).toFixed(2)}</td>
                              <td>{Number(item.peak_to_peak).toFixed(2)}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  )}
                </section>
              )}

              <section className="result-section">
                <div className="result-section-header">
                  <h4>文件摘要</h4>
                  <span className="success-pill">解析成功</span>
                </div>
                <div className="metric-grid">
                  <div className="metric-card">
                    <span>文件名</span>
                    <strong>{result.file_name}</strong>
                  </div>
                  <div className="metric-card">
                    <span>文件类型</span>
                    <strong>{result.file_type}</strong>
                  </div>
                  <div className="metric-card">
                    <span>数据规模</span>
                    <strong>{result.row_count ?? result.line_count ?? 0} 行 / {result.column_count ?? '-'} 列</strong>
                  </div>
                  <div className="metric-card">
                    <span>文件大小</span>
                    <strong>{formatFileSize(result.file_size_bytes)}</strong>
                  </div>
                </div>
              </section>

              {eegCheck && (
                <section className="result-section">
                  <div className="result-section-header">
                    <h4>EEG 数据检测</h4>
                    <span className={`status-pill ${eegCheck.is_possible_eeg ? 'good' : 'warn'}`}>
                      {eegCheck.is_possible_eeg ? '疑似 EEG 数据' : '需要人工确认'}
                    </span>
                  </div>
                  <div className="channel-summary">
                    <div>
                      <span>检测到通道</span>
                      <strong>{eegCheck.channel_count}</strong>
                    </div>
                    <div>
                      <span>时间列</span>
                      <strong>{eegCheck.detected_time_columns?.join('、') || '未检测到'}</strong>
                    </div>
                  </div>
                  <div className="tag-list">
                    {eegCheck.detected_channels?.map((channel) => (
                      <span className="channel-tag" key={channel}>{channel}</span>
                    ))}
                  </div>
                  {eegCheck.check_reasons?.length > 0 && (
                    <ul className="reason-list">
                      {eegCheck.check_reasons.map((reason) => (
                        <li key={reason}>{reason}</li>
                      ))}
                    </ul>
                  )}
                </section>
              )}

              {previewRows.length > 0 && (
                <section className="result-section">
                  <h4>数据预览</h4>
                  <div className="preview-table-wrap">
                    <table className="preview-table">
                      <thead>
                        <tr>
                          {previewColumns.map((column) => (
                            <th key={column}>{column}</th>
                          ))}
                        </tr>
                      </thead>
                      <tbody>
                        {previewRows.map((row, rowIndex) => (
                          <tr key={`${result.file_name}-${rowIndex}`}>
                            {previewColumns.map((column) => (
                              <td key={column}>{String(row[column] ?? '')}</td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </section>
              )}
            </div>
          ) : (
            <div className="brain-visualization">
              <div className="brain-core"></div>
              <div className="brain-ring"></div>
              <div className="brain-ring ring-2"></div>
              <p className="status-text">等待数据输入...</p>
            </div>
          )}
        </div>

        <div className="interpretability-card glass-panel">
          <h3>模型可解释性（SHAP/LIME）</h3>
          <div className="chart-placeholder">
            {bandContributions.map((item, index) => (
              <div className="bar-group" key={item.band}>
                <span className="label">{item.band} 波段权重</span>
                <div className="bar-bg">
                  <div
                    className="bar-fill"
                    style={{
                      width: `${Math.round(item.contribution * 100)}%`,
                      background: ['var(--accent-purple)', 'var(--accent-cyan)', 'var(--accent-blue)'][index % 3],
                    }}
                  ></div>
                </div>
              </div>
            ))}
          </div>

          {analysisResult && (
            <div className="explain-list">
              <h4>关键特征</h4>
              {analysisResult.top_features.map((item) => (
                <div className="explain-row" key={item.name}>
                  <span>{item.name}</span>
                  <strong>{Math.round(item.importance * 100)}%</strong>
                </div>
              ))}

              <h4>通道贡献</h4>
              {analysisResult.channel_contributions.map((item) => (
                <div className="explain-row" key={item.channel}>
                  <span>{item.channel}</span>
                  <strong>{Math.round(item.contribution * 100)}%</strong>
                </div>
              ))}
            </div>
          )}
        </div>

        <ChatPanel
          analysisResult={analysisResult}
          apiBaseUrl={settings.apiBaseUrl}
          settings={settings}
          uploadResult={result}
        />
      </div>
    </div>
  );
};

export default Dashboard;
