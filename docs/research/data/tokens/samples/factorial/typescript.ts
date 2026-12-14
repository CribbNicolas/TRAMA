function factorial(n: number): number {
  let result = 1;
  let x = n;
  while (x > 1) {
    result = result * x;
    x--;
  }
  return result;
}
