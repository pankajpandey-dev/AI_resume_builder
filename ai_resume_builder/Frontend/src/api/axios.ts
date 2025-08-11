import axios from "axios";

const instance = axios.create({
  baseURL: "https://example.com/api", // Replace with your API base URL
  headers: {
    "Content-Type": "application/json",
  },
});

export default instance;
