import axios from "axios";

const API_BASE_URL = "http://localhost:8000";

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
});

export const translateText = async (
  text,
  mode,
  sessionId,
  useContext = true,
) => {
  try {
    const response = await apiClient.post("/translate", {
      text,
      mode,
      session_id: sessionId,
      use_context: useContext,
    });
    return response.data;
  } catch (error) {
    throw error.response?.data || { detail: "Translation failed" };
  }
};

export const createSession = async (title, userId = "default_user") => {
  try {
    const response = await apiClient.post("/sessions", {
      title,
      user_id: userId,
    });
    return response.data;
  } catch (error) {
    throw error.response?.data || { detail: "Failed to create session" };
  }
};

export const getSession = async (sessionId) => {
  try {
    const response = await apiClient.get(`/sessions/${sessionId}`);
    return response.data;
  } catch (error) {
    throw error.response?.data || { detail: "Failed to get session" };
  }
};

export const getChatHistory = async (sessionId, limit = 100) => {
  try {
    const response = await apiClient.get(`/chat/${sessionId}?limit=${limit}`);
    return response.data;
  } catch (error) {
    throw error.response?.data || { detail: "Failed to get chat history" };
  }
};

export const uploadDocument = async (sessionId, file) => {
  try {
    const formData = new FormData();
    formData.append("file", file);

    const response = await apiClient.post(
      `/documents/upload?session_id=${sessionId}`,
      formData,
      {
        headers: {
          "Content-Type": "multipart/form-data",
        },
      },
    );
    return response.data;
  } catch (error) {
    throw error.response?.data || { detail: "Failed to upload document" };
  }
};

export const getSessionDocuments = async (sessionId) => {
  try {
    const response = await apiClient.get(`/documents/${sessionId}`);
    return response.data;
  } catch (error) {
    throw error.response?.data || { detail: "Failed to get documents" };
  }
};

export const extractBuzzwords = async (text) => {
  try {
    const response = await apiClient.post("/buzzwords/extract", { text });
    return response.data;
  } catch (error) {
    throw error.response?.data || { detail: "Failed to extract buzzwords" };
  }
};

export const getCachedBuzzwords = async () => {
  try {
    const response = await apiClient.get("/buzzwords/cache");
    return response.data;
  } catch (error) {
    throw error.response?.data || { detail: "Failed to get buzzwords" };
  }
};

export const getStats = async () => {
  try {
    const response = await apiClient.get("/stats");
    return response.data;
  } catch (error) {
    throw error.response?.data || { detail: "Failed to get stats" };
  }
};

export const healthCheck = async () => {
  try {
    const response = await apiClient.get("/health");
    return response.data;
  } catch (error) {
    throw error;
  }
};

export default apiClient;
