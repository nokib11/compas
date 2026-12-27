export type Split = Record<string, number>;

export function spent(split: Split): number {
  return Object.values(split).reduce((total, amount) => total + amount, 0);
}

/** Changes one area. The amount is limited to what is left of the budget. */
export function setAmount(split: Split, area: string, amount: number, budget: number): Split {
  const others = spent(split) - (split[area] ?? 0);
  return { ...split, [area]: Math.max(0, Math.min(amount, budget - others)) };
}

/** The same amount everywhere, rounded down to a whole step. */
export function equalSplit(areas: string[], budget: number, step: number): Split {
  const share = Math.floor(budget / areas.length / step) * step;
  return Object.fromEntries(areas.map((area) => [area, share]));
}

export function emptySplit(areas: string[]): Split {
  return Object.fromEntries(areas.map((area) => [area, 0]));
}
