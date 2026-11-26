
import { describe, expect, it } from "vitest";
import { formatCurrency, formatMonth } from "./format";

describe("formatCurrency", () => {
  it("formats a numeric amount in the requested currency", () => {
    expect(formatCurrency("1250.50", "PKR")).toContain("Rs 1,250.5");
  });
});

describe("formatMonth", () => {
  it("formats a YYYY-MM value as a readable month", () => {
    expect(formatMonth("2026-11")).toContain("Nov");
    expect(formatMonth("2026-11")).toContain("2026");
  });
});
