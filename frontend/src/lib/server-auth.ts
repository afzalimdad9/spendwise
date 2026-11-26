
import { cookies } from "next/headers";

export type CurrentUser = {
  id: string;
  email: string;
  currency_code: string;
  is_active: boolean;
};

export async function getCurrentUser(): Promise<CurrentUser | null> {
  const token = (await cookies()).get("spendwise_access_token")?.value;
  if (!token) return null;

  const apiUrl = process.env.SPENDWISE_API_URL ?? "http://127.0.0.1:8000/api/v1";
  try {
    const response = await fetch(`${apiUrl}/auth/me`, {
      headers: { Authorization: `Bearer ${token}` },
      cache: "no-store",
    });
    if (!response.ok) return null;
    return (await response.json()) as CurrentUser;
  } catch {
    return null;
  }
}
