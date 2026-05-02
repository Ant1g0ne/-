import { useEffect, useState } from 'react';
import { getModelReports } from '../services/apiClient';
import './ReportsPanel.css';

const formatPercent = (value) => {
  if (typeof value !== 'number') return '暂无';
  return `${Math.round(value * 100)}%`;
};

const formatMetric = (value) => {
  if (typeof value !== 'number') return '-';
  return value.toFixed(2);
};

const ReportsPanel = ({ apiBaseUrl, backendStatus }) => {
  const [reports, setReports] = useState([]);
  const [selectedReportName, setSelectedReportName] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState('');

  useEffect(() => {
    let isMounted = true;

    const loadReports = async () => {
      if (backendStatus === 'offline') {
        setReports([]);
        return;
      }

      setIsLoading(true);
      setErrorMessage('');

      try {
        const payload = await getModelReports(apiBaseUrl);
        if (!isMounted) return;
        const nextReports = payload.reports || [];
        setReports(nextReports);
        setSelectedReportName((currentName) => (
          nextReports.some((report) => report.file_name === currentName)
            ? currentName
            : nextReports[0]?.file_name || ''
        ));
      } catch (error) {
        if (!isMounted) return;
        setErrorMessage(error.message || '训练报告读取失败，请检查后端服务。');
      } finally {
        if (isMounted) {
          setIsLoading(false);
        }
      }
    };

    loadReports();

    return () => {
      isMounted = false;
    };
  }, [apiBaseUrl, backendStatus]);

  const selectedReport = reports.find((report) => report.file_name === selectedReportName) || reports[0];
  const classRows = selectedReport?.classification_report
    ? Object.entries(selectedReport.classification_report).filter(([key]) => ['0', '1'].includes(key))
    : [];

  return (
    <div className="reports-panel animate-fade-in">
      <header className="reports-header">
        <p className="eyebrow">Experiments</p>
        <h1>模型实验报告</h1>
        <p>读取后端 `ml/reports` 中的训练报告，用于展示 DEAP baseline 的实验结果。</p>
      </header>

      {errorMessage && <p className="reports-error">{errorMessage}</p>}

      {isLoading && (
        <section className="reports-card glass-panel">
          <p className="reports-empty">正在读取训练报告...</p>
        </section>
      )}

      {!isLoading && !selectedReport && (
        <section className="reports-card glass-panel">
          <p className="reports-empty">
            暂未发现训练报告。DEAP 数据下载完成后，运行 `python -m ml.train_baseline` 会生成报告。
          </p>
        </section>
      )}

      {!isLoading && selectedReport && (
        <div className="reports-layout">
          <aside className="reports-list glass-panel">
            <h3>报告列表</h3>
            {reports.map((report) => (
              <button
                className={`report-list-item ${selectedReport.file_name === report.file_name ? 'active' : ''}`}
                key={report.file_name}
                type="button"
                onClick={() => setSelectedReportName(report.file_name)}
              >
                <span>{report.is_demo ? 'Demo' : 'Real'} · {report.target}</span>
                <strong>{formatPercent(report.accuracy)}</strong>
                <small>{report.file_name}</small>
              </button>
            ))}
          </aside>

          <section className="reports-card glass-panel">
            <div className="reports-card-header">
              <div>
                <h3>{selectedReport.target} · {selectedReport.model_type || 'random_forest'}</h3>
                <p>{selectedReport.file_name}</p>
              </div>
              <strong>{formatPercent(selectedReport.accuracy)}</strong>
            </div>

            {selectedReport.is_demo && (
              <p className="reports-demo-note">
                当前展示的是示例报告，用于 DEAP 数据下载完成前的页面验收；真实训练完成后会优先展示 `ml/reports` 中的报告。
              </p>
            )}

            <div className="reports-metric-grid">
              <div>
                <span>模型类型</span>
                <strong>{selectedReport.model_type || 'random_forest'}</strong>
              </div>
              <div>
                <span>标签阈值</span>
                <strong>{selectedReport.threshold ?? '-'}</strong>
              </div>
              <div>
                <span>采样率</span>
                <strong>{selectedReport.sample_rate ?? '-'} Hz</strong>
              </div>
              <div>
                <span>被试数量</span>
                <strong>{selectedReport.subjects_used ?? '-'}</strong>
              </div>
              <div>
                <span>样本行数</span>
                <strong>{selectedReport.rows ?? '-'}</strong>
              </div>
              <div>
                <span>特征数量</span>
                <strong>{selectedReport.feature_count ?? '-'}</strong>
              </div>
            </div>

            {selectedReport.confusion_matrix?.length > 0 && (
              <div className="confusion-block">
                <h4>混淆矩阵</h4>
                <table className="confusion-table">
                  <tbody>
                    {selectedReport.confusion_matrix.map((row, rowIndex) => (
                      <tr key={`row-${rowIndex}`}>
                        {row.map((cell, cellIndex) => (
                          <td key={`${rowIndex}-${cellIndex}`}>{cell}</td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}

            {classRows.length > 0 && (
              <div className="classification-block">
                <h4>分类指标</h4>
                <div className="classification-table-wrap">
                  <table className="classification-table">
                    <thead>
                      <tr>
                        <th>类别</th>
                        <th>Precision</th>
                        <th>Recall</th>
                        <th>F1</th>
                      </tr>
                    </thead>
                    <tbody>
                      {classRows.map(([label, metrics]) => (
                        <tr key={label}>
                          <td>{label === '1' ? '高情绪分组' : '低情绪分组'}</td>
                          <td>{formatMetric(metrics.precision)}</td>
                          <td>{formatMetric(metrics.recall)}</td>
                          <td>{formatMetric(metrics['f1-score'])}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            <div className="reports-paths">
              <p>模型文件：{selectedReport.model_path || '暂无'}</p>
              <p>特征表：{selectedReport.feature_table_path || '暂无'}</p>
              {selectedReport.note && <p>备注：{selectedReport.note}</p>}
            </div>
          </section>
        </div>
      )}
    </div>
  );
};

export default ReportsPanel;
