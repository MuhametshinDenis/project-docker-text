const UNITS_IN_MS = {
  ms: 1,
  s: 1000,
  m: 1000 * 60,
  h: 1000 * 60 * 60,
  d: 1000 * 60 * 60 * 24,
  w: 1000 * 60 * 60 * 24 * 7,
  mo: 1000 * 60 * 60 * 24 * 30,
} as const;

type DurationUnit = keyof typeof UNITS_IN_MS;
type OutputUnit = 'ms' | 's';

/**
 * Parses a duration string into a numeric time value.
 *
 * Supported formats:
 * - `ms` — milliseconds
 * - `s`  — seconds
 * - `m`  — minutes
 * - `h`  — hours
 * - `d`  — days
 * - `w`  — weeks
 * - `mo` — months (30 days)
 *
 * Examples:
 * ```ts
 * parseDuration('500ms');        // 500
 * parseDuration('30s', 'ms');    // 30000
 * parseDuration('5m', 's');      // 300
 * parseDuration('1h');           // 3600000
 * parseDuration('30d', 's');     // 2592000
 * parseDuration('1mo');          // 2592000000
 * ```
 *
 * @param value  Duration string in the format `<number><unit>` (e.g. `"30d"`, `"5m"`, `"500ms"`).
 * @param output Output unit of the result:
 * - `"ms"` — milliseconds (default)
 * - `"s"`  — seconds
 *
 * @returns Parsed duration as a number in the requested output unit.
 *
 * @throws {Error} If the duration format is invalid or unsupported.
 */
export function parseDuration(
  value: string,
  output: OutputUnit = 'ms',
): number {
  const match = value.trim().match(/^(\d+)(ms|s|m|h|d|w|mo)$/);

  if (!match) {
    throw new Error(`Invalid duration format: "${value}"`);
  }

  const amount = Number(match[1]);
  const unit = match[2] as DurationUnit;

  const milliseconds = amount * UNITS_IN_MS[unit];

  return output === 's' ? Math.floor(milliseconds / 1000) : milliseconds;
}
