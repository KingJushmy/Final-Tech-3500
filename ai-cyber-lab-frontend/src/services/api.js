import axios from "axios";

const API_URL =
  import.meta.env.VITE_API_URL?.replace(/\/+$/, "") ||
  "http://localhost:8000";

export const analyzeIncident = async (incident) => {
  const response = await axios.post(`${API_URL}/analyze`, { incident });
  return response.data;
};

export const getMetrics = async () => {
  const response = await axios.get(`${API_URL}/metrics`);
  return response.data;
};
