use criterion::{criterion_group, criterion_main, Criterion};
use utils::{run_bench, DUMMY_BUF_DATA};

mod rust_crypto_benches {
    use super::*;
    use sha2::{Digest, Sha256};

    pub fn hash() -> impl Fn() {
        move || {
            let mut ctx = Sha256::new();
            ctx.update(&DUMMY_BUF_DATA);
            ctx.update(&DUMMY_BUF_DATA);
            ctx.update(&DUMMY_BUF_DATA);
            let _ = ctx.finalize();
        }
    }
}

mod ring_benches {
    use super::*;
    use ring::digest::{self, Context};

    pub fn hash() -> impl Fn() {
        move || {
            let mut ctx = Context::new(&digest::SHA256);
            ctx.update(&DUMMY_BUF_DATA);
            ctx.update(&DUMMY_BUF_DATA);
            ctx.update(&DUMMY_BUF_DATA);
            let _ = ctx.finish();
        }
    }
}

fn sha256(c: &mut Criterion) {
    let mut group = c.benchmark_group("sha256");

    run_bench("rust-crypto", &mut group, rust_crypto_benches::hash());
    run_bench("ring", &mut group, ring_benches::hash());
}

criterion_group!(benches, sha256);
criterion_main!(benches);
