import { describe, expect, it } from "vitest";
import { count, money, percent, signedMoney } from "./format";
import { emptySplit, equalSplit, setAmount, spent } from "./split";

describe("format", () => {
  it("shows whole dollars with a clear sign", () => {
    expect(money(1234.5)).toBe("$1,235");
    expect(money(-500)).toBe("−$500");
    expect(money(-0.2)).toBe("$0");
    expect(signedMoney(500)).toBe("+$500");
    expect(signedMoney(0)).toBe("$0");
  });

  it("shows counts and shares", () => {
    expect(count(1000)).toBe("1,000");
    expect(percent(0.1234)).toBe("12.3%");
    expect(percent(1)).toBe("100%");
  });
});

describe("split", () => {
  it("never goes over the budget", () => {
    const split = setAmount({ A: 600, B: 0 }, "B", 900, 1000);

    expect(split).toEqual({ A: 600, B: 400 });
    expect(spent(split)).toBe(1000);
  });

  it("lets an area go down again and never below zero", () => {
    expect(setAmount({ A: 600, B: 400 }, "A", 100, 1000)).toEqual({ A: 100, B: 400 });
    expect(setAmount({ A: 600 }, "A", -5, 1000)).toEqual({ A: 0 });
  });

  it("splits equally in whole steps", () => {
    expect(equalSplit(["A", "B", "C"], 1000, 100)).toEqual({ A: 300, B: 300, C: 300 });
    expect(emptySplit(["A"])).toEqual({ A: 0 });
  });
});
