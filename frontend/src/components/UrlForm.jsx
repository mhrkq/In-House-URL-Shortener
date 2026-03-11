import { useState } from 'react';
import axios from 'axios';

export default function UrlForm() {
  const [originalUrl, setOriginalUrl] = useState('');
  const [customAlias, setCustomAlias] = useState('');
  const [shortUrl, setShortUrl] = useState('');
  const [expiry, setExpiry] = useState('never');
  const username = localStorage.getItem("username");

  const handleSubmit = async (e) => {
    e.preventDefault();

    try {
      // const res = await axios.post('http://localhost:8000/shorten', {
      // const res = await axios.post('http://10.2.2.50:8000/shorten', {
      const res = await axios.post('/shorten', {
        owner: username,
        original_url: originalUrl,
        custom_alias: customAlias || undefined,
        expiry_duration: expiry,
      });

      // setShortUrl(`http://localhost:8000/${res.data.short_code}`);
      // setShortUrl(`http://10.2.2.50:8000/${res.data.short_code}`);

      // const baseUrl = window.location.origin;
      // const baseUrl = "http://sin7vdevops001.intlsos.com";
      const baseUrl = "http://link";
      setShortUrl(`${baseUrl}/${res.data.short_code}`);

      // setShortUrl(`http://10.2.2.50/${res.data.short_code}`);
    } catch (err) {
      alert(err?.response?.data?.detail || 'Failed to shorten URL');
      console.error(err);
    }
  };

  return (
    <div className="max-w-3xl p-6 bg-white rounded-2xl shadow">
      <h2 className="text-xl font-bold mb-4">Shorten a URL</h2>
      <form onSubmit={handleSubmit} className="space-y-4">
        <input
          type="url"
          placeholder="Enter original URL"
          value={originalUrl}
          onChange={(e) => setOriginalUrl(e.target.value)}
          className="w-full p-2 border rounded"
          required
        />
        <input
          type="text"
          placeholder="Custom alias (optional)"
          value={customAlias}
          onChange={(e) => setCustomAlias(e.target.value)}
          className="w-full p-2 border rounded"
        />
        <div>
          <h3 className="text-black-600 font-medium mb-2">Expiry:</h3>
          <select
            value={expiry}
            onChange={(e) => setExpiry(e.target.value)}
            className="w-1/2 p-2 pr-12 border rounded"
          >
            <option value="never">Never</option>
            <option value="10m">10 minutes</option>
            <option value="1h">1 hour</option>
            <option value="1d">1 day</option>
            <option value="7d">7 days</option>
            <option value="1mo">1 month</option>
          </select>
        </div>
        <div className="flex items-center gap-4">
          <button
            type="submit"
            className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700"
          >
            Shorten
          </button>

          {shortUrl && (
            <div className="text-sm">
              <span className="text-green-600 text-base mr-1 align-middle">Short URL:</span>
              <a
                href={shortUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="text-blue-500 underline text-base truncate max-w-[200px] inline-block whitespace-nowrap overflow-hidden align-middle"
              >
                {shortUrl}
              </a>
            </div>
          )}
        </div>
      </form>
    </div>
  );
}