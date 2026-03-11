import axios from 'axios';

const BASE_URL = 'http://localhost:8000';

export const createShortUrl = async (originalUrl, alias = '') => {
  try {
    const response = await axios.post(`${BASE_URL}/shorten`, {
      original_url: originalUrl,
      custom_alias: alias,
    });
    return response.data;
  } catch (err) {
    console.error('Error creating short URL:', err);
  }
};

export const getAllUrls = async () => {
  try {
    const response = await axios.get(`${BASE_URL}/urls`);
    return response.data;
  } catch (err) {
    console.error('Error fetching URLs:', err);
    return [];
  }
};