import UrlForm from '../components/UrlForm';
import UrlTable from '../components/UrlTable';
import Account from '../components/Account';

export default function Home() {
  return (
    <div className="min-h-screen bg-gray-100 p-4">
      <div className="flex justify-center gap-6 mt-5">
        <Account />
        <UrlForm />
      </div>
      <UrlTable />
    </div>
  );
}