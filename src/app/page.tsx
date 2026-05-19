import { readDashboardData } from "@/lib/data";
import { Dashboard } from "@/components/dashboard";

export default async function Home() {
  const data = await readDashboardData();
  return <Dashboard initialData={data} />;
}
