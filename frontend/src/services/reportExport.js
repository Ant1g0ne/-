const sanitizeFilePart = (value = 'analysis') => (
  String(value)
    .replace(/\.[^.]+$/, '')
    .replace(/[^A-Za-z0-9_-]+/g, '_')
    .replace(/^_+|_+$/g, '')
    .slice(0, 80) || 'analysis'
);

const formatPercent = (value) => {
  if (typeof value !== 'number') return '-';
  return `${Math.round(value * 100)}%`;
};

const formatNumber = (value, digits = 4) => {
  if (typeof value !== 'number') return value ?? '-';
  return Number(value.toFixed(digits));
};

const buildReportPayload = ({ uploadResult, analysisResult, settings }) => ({
  exported_at: new Date().toISOString(),
  settings: {
    sample_rate: settings.sampleRate,
    model_name: settings.modelName,
    api_base_url: settings.apiBaseUrl,
  },
  file: uploadResult,
  analysis: analysisResult,
});

export const downloadTextFile = ({ fileName, mimeType, content }) => {
  const blob = new Blob([content], { type: mimeType });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = fileName;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
};

export const exportAnalysisJson = ({ uploadResult, analysisResult, settings }) => {
  const baseName = sanitizeFilePart(uploadResult?.file_name);
  const payload = buildReportPayload({ uploadResult, analysisResult, settings });

  downloadTextFile({
    fileName: `${baseName}_analysis_report.json`,
    mimeType: 'application/json;charset=utf-8',
    content: JSON.stringify(payload, null, 2),
  });
};

export const exportAnalysisMarkdown = ({ uploadResult, analysisResult, settings }) => {
  const baseName = sanitizeFilePart(uploadResult?.file_name);

  downloadTextFile({
    fileName: `${baseName}_analysis_report.md`,
    mimeType: 'text/markdown;charset=utf-8',
    content: buildMarkdownReport({ uploadResult, analysisResult, settings }),
  });
};

export const buildMarkdownReport = ({ uploadResult, analysisResult, settings }) => {
  const eegCheck = uploadResult?.eeg_check;
  const featureSummary = analysisResult?.feature_summary;

  return [
    '# EEG 情感分析报告',
    '',
    `导出时间：${new Date().toLocaleString()}`,
    '',
    '## 文件信息',
    '',
    `- 文件名：${uploadResult?.file_name || '-'}`,
    `- 文件类型：${uploadResult?.file_type || '-'}`,
    `- 文件大小：${uploadResult?.file_size_bytes ?? '-'} bytes`,
    `- 数据规模：${uploadResult?.row_count ?? uploadResult?.line_count ?? '-'} 行 / ${uploadResult?.column_count ?? '-'} 列`,
    '',
    '## EEG 检测',
    '',
    `- 是否疑似 EEG：${eegCheck?.is_possible_eeg ? '是' : '否'}`,
    `- 检测通道数：${eegCheck?.channel_count ?? '-'}`,
    `- 检测通道：${eegCheck?.detected_channels?.join(', ') || '-'}`,
    `- 时间列：${eegCheck?.detected_time_columns?.join(', ') || '-'}`,
    '',
    '## 分析结论',
    '',
    `- 情感类别：${analysisResult?.emotion || '-'}`,
    `- 置信度：${formatPercent(analysisResult?.confidence)}`,
    `- 模型名称：${analysisResult?.model_name || settings.modelName}`,
    `- 模型来源：${analysisResult?.model_source || '-'}`,
    `- 模型说明：${analysisResult?.model_message || '-'}`,
    '',
    analysisResult?.summary || '',
    '',
    '## 特征提取概览',
    '',
    `- 有效通道：${featureSummary?.channel_count ?? '-'}`,
    `- 采样率：${featureSummary?.sample_rate ?? settings.sampleRate} Hz`,
    `- 有效行数：${featureSummary?.row_count ?? '-'}`,
    `- 估算时长：${featureSummary?.duration_seconds ?? '-'} 秒`,
    '',
    '### 通道统计',
    '',
    '| 通道 | 均值 | 标准差 | RMS | 峰峰值 |',
    '| --- | ---: | ---: | ---: | ---: |',
    ...(featureSummary?.channel_features || []).map((item) => (
      `| ${item.channel} | ${formatNumber(item.mean)} | ${formatNumber(item.std)} | ${formatNumber(item.rms)} | ${formatNumber(item.peak_to_peak)} |`
    )),
    '',
    '## 关键特征',
    '',
    ...(analysisResult?.top_features || []).map((item) => (
      `- ${item.name}：${formatPercent(item.importance)}`
    )),
    '',
    '## 通道贡献',
    '',
    ...(analysisResult?.channel_contributions || []).map((item) => (
      `- ${item.channel}：${formatPercent(item.contribution)}`
    )),
    '',
    '## 频段贡献',
    '',
    ...(analysisResult?.band_contributions || []).map((item) => (
      `- ${item.band}：${formatPercent(item.contribution)}`
    )),
    '',
    '## 说明',
    '',
    '本报告用于课程设计、毕设演示和研究辅助。若模型来源为 fallback 或 mock，请勿将结果作为医学诊断依据。',
    '',
  ].join('\n');
};
