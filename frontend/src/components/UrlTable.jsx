import { useEffect, useState } from 'react';
import axios from 'axios';

export default function UrlTable() {
  const [urls, setUrls] = useState([]);
  const [loading, setLoading] = useState(true);

  const username = localStorage.getItem('username');

  const fetchUrls = async () => {
    try {
      // const res = await axios.get('http://localhost:8000/urls');
      const res = await axios.get('http://10.2.2.50:8000/urls', {
        headers: {
          'X-User': username
        }
      });
      setUrls(res.data);
    } catch (err) {
      console.error('Error fetching URL history:', err);
    } finally {
      setLoading(false);
    }
  };

  const deleteUrl = async (shortCode) => {
    if (!window.confirm("Are you sure you want to delete this URL?")) return;

    try {
      const username = localStorage.getItem("username");
      await axios.delete(`http://10.2.2.50:8000/urls/${shortCode}`, {
        headers: {
          "x-user": username
        }
      });
      setUrls(urls.filter((url) => url.short_code !== shortCode));
    } catch (err) {
      console.error('Error deleting URL:', err);
      alert("Failed to delete URL.");
    }
  };

  useEffect(() => {
    fetchUrls();
  }, []);

  if (loading) {
    return <p className="text-center mt-6">Loading...</p>;
  }

  return (
    <div className="w-full max-w-5xl mx-auto mt-10 bg-white p-6 rounded-2xl shadow">
      <h2 className="text-xl font-bold mb-4">Link History</h2>
      <div className="overflow-x-auto">
        <table className="w-full border text-sm">
          <thead>
            <tr className="bg-gray-100 text-left">
              <th className="p-2 border">Original URL</th>
              <th className="p-2 border">Short URL</th>
              {/* <th className="p-2 border">Redirects</th> */}
              <th className="p-2 border">Expires</th>
              <th className="p-2 border">Delete</th>
            </tr>
          </thead>
          <tbody>
            {urls.map((url) => (
              <tr key={url.short_code}>
                <td className="p-2 border truncate max-w-xs">
                  <a href={url.original_url} target="_blank" className="text-blue-500 underline">
                    {url.original_url}
                  </a>
                </td>
                <td className="p-2 border truncate max-w-xs">
                  <a href={url.short_url} target="_blank" className="text-blue-600 underline">
                    {url.short_url}
                  </a>
                </td>
                {/* <td className="p-2 border text-center">{url.clicks}</td> */}
                <td className="p-2 border text-center">
                  {url.expires_at ? new Date(url.expires_at).toLocaleString() : 'Never'}
                </td>
                <td className="p-2 border text-center">
                  <button
                    className="bg-red-600 text-white px-4 py-2 rounded hover:bg-red-700"
                    onClick={() => deleteUrl(url.short_code)}
                  >
                    Delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}