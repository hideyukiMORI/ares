//! Replace this smoke test with the first accepted domain contract.

#[test]
fn bootstrap_crate_name_matches_template() {
    assert_eq!(env!("CARGO_PKG_NAME"), "app");
}
