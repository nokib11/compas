const dollars = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
  maximumFractionDigits: 0,
});

/** 1234.5 becomes "$1,235"; negative amounts use a real minus sign. */
export function money(value: number): string {
  const rounded = Math.round(value);
  return (rounded < 0 ? "−" : "") + dollars.format(Math.abs(rounded));
}

/** Like money, but always shows the direction: "+$500" or "−$500". */
export function signedMoney(value: number): string {
  return Math.round(value) > 0 ? `+${money(value)}` : money(value);
}

export function count(value: number): string {
  return value.toLocaleString("en-US");
}

export function percent(share: number): string {
  return `${(share * 100).toLocaleString("en-US", { maximumFractionDigits: 1 })}%`;
}
