#[path = "../runtime/bound_input.rs"]
pub mod bound_input;
pub mod diagnostic;
pub mod files;
#[path = "../runtime/interpreter.rs"]
pub mod interpreter;
pub mod ir;
pub mod semantic;
pub mod syntax;

use diagnostic::Diagnostic;
use ir::Program;

pub fn compile(source: &str, locale: &str) -> Result<Program, Diagnostic> {
    let registry = syntax::Registry::load(locale)?;
    let ast = syntax::parse(source, &registry)?;
    let program = semantic::lower(&ast, &registry)?;
    ir::verify(&program)?;
    Ok(program)
}
