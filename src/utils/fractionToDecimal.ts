export function fractionToDecimal(numerator: number, denominator: number): string {
  if (numerator === 0) return '0';
  let result = '';
  // Determine the sign
  const negative = (numerator < 0) ^ (denominator < 0);
  if (negative) result += '-';

  const num = Math.abs(numerator);
  const den = Math.abs(denominator);

  const integerPart = Math.floor(num / den);
  result += integerPart.toString();

  let remainder = num % den;
  if (remainder === 0) return result;

  result += '.';
  const seen = new Map<number, number>(); // remainder -> position in result string
  while (remainder !== 0) {
    if (seen.has(remainder)) {
      const pos = seen.get(remainder)!;
      result = result.slice(0, pos) + '(' + result.slice(pos) + ')';
      break;
    }
    seen.set(remainder, result.length);
    remainder *= 10;
    const digit = Math.floor(remainder / den);
    result += digit.toString();
    remainder %= den;
  }
  return result;
}
