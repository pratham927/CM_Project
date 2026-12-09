import { NextRequest } from "next/server";
import { forward } from "@/lib/backend";

// GET /api/profile → the signed-in ASHA's saved details, session counts and concept gaps
export async function GET() {
  return forward("/profile");
}

// PUT /api/profile → save name, block, district and preferred language to the account
export async function PUT(request: NextRequest) {
  return forward("/profile", { method: "PUT", body: await request.text() });
}

// DELETE /api/profile → clear the saved details (sessions and visits stay)
export async function DELETE() {
  return forward("/profile", { method: "DELETE" });
}
