
import { getCurrentUser } from "@/lib/server-auth";
import { Workspace } from "@/components/workspace";
import { redirect } from "next/navigation";

export const dynamic = "force-dynamic";

export default async function DashboardPage() {
  const user = await getCurrentUser();
  if (!user) redirect("/login");
  return <Workspace user={user} />;
}
