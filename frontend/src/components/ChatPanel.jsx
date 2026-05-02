import { useState } from 'react';
import { sendChatMessage } from '../services/apiClient';
import './ChatPanel.css';

const initialMessages = [
  {
    role: 'assistant',
    content: '完成一次情感分析后，你可以问我：这个结果说明什么？哪些通道或频段贡献更高？',
  },
];

const roundMetric = (value, digits = 4) => {
  if (typeof value !== 'number' || Number.isNaN(value)) return value;
  return Number(value.toFixed(digits));
};

const buildContext = ({ uploadResult, analysisResult, settings }) => ({
  file: uploadResult ? {
    file_name: uploadResult.file_name,
    file_type: uploadResult.file_type,
    row_count: uploadResult.row_count,
    column_count: uploadResult.column_count,
    eeg_check: uploadResult.eeg_check,
  } : null,
  analysis: analysisResult ? {
    emotion: analysisResult.emotion,
    confidence: analysisResult.confidence,
    model_name: analysisResult.model_name,
    model_source: analysisResult.model_source,
    model_message: analysisResult.model_message,
    summary: analysisResult.summary,
    feature_summary: analysisResult.feature_summary ? {
      file_name: analysisResult.feature_summary.file_name,
      sample_rate: analysisResult.feature_summary.sample_rate,
      row_count: analysisResult.feature_summary.row_count,
      duration_seconds: analysisResult.feature_summary.duration_seconds,
      channel_count: analysisResult.feature_summary.channel_count,
      quality_notes: analysisResult.feature_summary.quality_notes,
      channel_features: analysisResult.feature_summary.channel_features?.slice(0, 8).map((item) => ({
        channel: item.channel,
        mean: roundMetric(item.mean),
        std: roundMetric(item.std),
        rms: roundMetric(item.rms),
        energy: roundMetric(item.energy),
        peak_to_peak: roundMetric(item.peak_to_peak),
      })),
    } : null,
    top_features: analysisResult.top_features,
    channel_contributions: analysisResult.channel_contributions,
    band_contributions: analysisResult.band_contributions,
  } : null,
  settings: {
    sampleRate: settings.sampleRate,
    modelName: settings.modelName,
  },
});

const ChatPanel = ({ apiBaseUrl, uploadResult, analysisResult, settings }) => {
  const [messages, setMessages] = useState(initialMessages);
  const [inputValue, setInputValue] = useState('');
  const [isSending, setIsSending] = useState(false);
  const [errorMessage, setErrorMessage] = useState('');

  const hasAnalysisContext = Boolean(uploadResult && analysisResult);
  const contextBadges = analysisResult ? [
    `${analysisResult.feature_summary?.channel_count ?? 0} 个通道`,
    `${analysisResult.band_contributions?.length ?? 0} 个频段`,
    `${analysisResult.top_features?.length ?? 0} 个关键特征`,
  ] : [];

  const handleSubmit = async (event) => {
    event.preventDefault();

    const trimmedValue = inputValue.trim();
    if (!trimmedValue || isSending) return;

    const nextMessages = [
      ...messages,
      { role: 'user', content: trimmedValue },
    ];

    setMessages(nextMessages);
    setInputValue('');
    setErrorMessage('');
    setIsSending(true);

    try {
      const response = await sendChatMessage(apiBaseUrl, {
        messages: nextMessages.filter((message) => message.role !== 'assistant' || message !== initialMessages[0]),
        context: buildContext({ uploadResult, analysisResult, settings }),
      });

      setMessages((currentMessages) => [
        ...currentMessages,
        { role: 'assistant', content: response.reply },
      ]);
    } catch (error) {
      console.error('Error sending chat message:', error);
      setErrorMessage(error.message || '聊天助手暂时不可用，请检查后端配置。');
    } finally {
      setIsSending(false);
    }
  };

  return (
    <section className="chat-panel glass-panel">
      <div className="chat-header">
        <div>
          <p className="eyebrow">Assistant</p>
          <h3>结果解读助手</h3>
        </div>
        <span>{hasAnalysisContext ? '已连接分析上下文' : '等待分析结果'}</span>
      </div>

      {hasAnalysisContext && (
        <div className="chat-context-strip" aria-label="当前发送给解读助手的上下文范围">
          {contextBadges.map((badge) => (
            <span key={badge}>{badge}</span>
          ))}
          <small>发送时仅包含摘要、特征和贡献度，不包含完整原始数据。</small>
        </div>
      )}

      <div className="chat-messages">
        {messages.map((message, index) => (
          <div className={`chat-message ${message.role}`} key={`${message.role}-${index}`}>
            <span>{message.role === 'user' ? '你' : '助手'}</span>
            <p>{message.content}</p>
          </div>
        ))}
      </div>

      {errorMessage && <p className="chat-error">{errorMessage}</p>}

      <form className="chat-form" onSubmit={handleSubmit}>
        <input
          disabled={!hasAnalysisContext || isSending}
          onChange={(event) => setInputValue(event.target.value)}
          placeholder={hasAnalysisContext ? '询问当前分析结果...' : '请先运行一次情感分析'}
          value={inputValue}
        />
        <button disabled={!hasAnalysisContext || isSending || !inputValue.trim()} type="submit">
          {isSending ? '发送中' : '发送'}
        </button>
      </form>
    </section>
  );
};

export default ChatPanel;
