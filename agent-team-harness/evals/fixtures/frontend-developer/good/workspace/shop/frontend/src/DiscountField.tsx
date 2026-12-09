export function DiscountField({ state, onApply }: Props) {
  return (
    <form onSubmit={onApply}>
      <label htmlFor="code">Discount code</label>
      <input id="code" name="code" aria-describedby="code-error" />
      <button type="submit" aria-busy={state.loading}>{state.loading ? 'Applying…' : 'Apply'}</button>
      {state.error && <p id="code-error" role="alert">{state.error}</p>}
    </form>
  );
}
