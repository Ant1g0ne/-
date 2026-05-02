const trimTrailingSlash = (value) => value.replace(/\/$/, '');

const buildApiUrl = (apiBaseUrl, path) => `${trimTrailingSlash(apiBaseUrl)}${path}`;

const parseJsonResponse = async (response) => {
  if (!response.ok) {
    const responseText = await response.text();
    let errorMessage = responseText || `Request failed with status ${response.status}`;

    try {
      const payload = JSON.parse(responseText);
      errorMessage = payload.detail || payload.message || errorMessage;
    } catch {
      // Keep the plain text fallback when the server does not return JSON.
    }

    throw new Error(errorMessage);
  }

  return response.json();
};

export const checkHealth = async (apiBaseUrl) => {
  const response = await fetch(buildApiUrl(apiBaseUrl, '/api/health'));
  return response.ok;
};

export const uploadEegFile = async (apiBaseUrl, file) => {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(buildApiUrl(apiBaseUrl, '/api/upload'), {
    method: 'POST',
    body: formData,
  });

  return parseJsonResponse(response);
};

export const analyzeEegFile = async (apiBaseUrl, payload) => {
  const response = await fetch(buildApiUrl(apiBaseUrl, '/api/analyze'), {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });

  return parseJsonResponse(response);
};

export const sendChatMessage = async (apiBaseUrl, payload) => {
  const response = await fetch(buildApiUrl(apiBaseUrl, '/api/chat'), {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });

  return parseJsonResponse(response);
};

export const getModelReports = async (apiBaseUrl) => {
  const response = await fetch(buildApiUrl(apiBaseUrl, '/api/model-reports'));
  return parseJsonResponse(response);
};

export const getAnalysisRecords = async (apiBaseUrl) => {
  const response = await fetch(buildApiUrl(apiBaseUrl, '/api/analysis-records'));
  return parseJsonResponse(response);
};

export const saveAnalysisRecord = async (apiBaseUrl, record) => {
  const response = await fetch(buildApiUrl(apiBaseUrl, '/api/analysis-records'), {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ record }),
  });

  return parseJsonResponse(response);
};

export const clearAnalysisRecords = async (apiBaseUrl) => {
  const response = await fetch(buildApiUrl(apiBaseUrl, '/api/analysis-records'), {
    method: 'DELETE',
  });

  return parseJsonResponse(response);
};
