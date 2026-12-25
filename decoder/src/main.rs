//! f3d2sc-decode: decode a Fusion .f3d with cadmpeg into its neutral IR (JSON) and,
//! optionally, write the final B-rep as STEP AP214 for reference measurements.
use cadmpeg_codec_f3d::F3dCodec;
use cadmpeg_codec_step::StepCodec;
use cadmpeg_ir::codec::write::{target::TargetRequest, EncodeInput, Encoder};
use cadmpeg_ir::{Codec, DecodeOptions};
use std::process::ExitCode;

/// Write the archive's design streams (everything but the B-rep blobs and previews) under `dir`,
/// uncompressed, keeping their archive paths. The converter reads parameters cadmpeg leaves
/// native from them.
fn extract_streams(bytes: &[u8], dir: &std::path::Path) -> Result<(), String> {
    use cadmpeg_core::decode::{DecodeArena, DecodeContext, DecodePolicy, ResourceLimits};
    let arena = DecodeArena::new();
    let policy = DecodePolicy { limits: ResourceLimits::service() };
    let (ctx, root) = DecodeContext::from_root_bytes(bytes, &arena, &policy).map_err(|e| e.to_string())?;
    let snap = cadmpeg_container::ArchiveSnapshot::new(&ctx, root).map_err(|e| e.to_string())?;
    let names: Vec<String> = snap.entries().iter().map(|e| e.name.clone()).collect();
    for name in names {
        let keep = name.ends_with(".dat") || name.ends_with(".protein");
        if !keep || name.contains("..") || name.starts_with('/') {
            continue;
        }
        let view = snap.open(&ctx, &name).map_err(|e| format!("{name}: {e}"))?;
        let out = dir.join(&name);
        if let Some(parent) = out.parent() {
            std::fs::create_dir_all(parent).map_err(|e| e.to_string())?;
        }
        std::fs::write(&out, view.window()).map_err(|e| format!("{}: {e}", out.display()))?;
    }
    Ok(())
}

/// `--entry <in.f3d> <name> <out>`: write one archive entry, decompressed.
fn extract_entry(a: &[String]) -> Result<(), String> {
    use cadmpeg_core::decode::{DecodeArena, DecodeContext, DecodePolicy, ResourceLimits};
    let (path, name, out) = match a {
        [_, _, p, n, o, ..] => (p, n, o),
        _ => return Err("usage: f3d2sc-decode --entry <in.f3d> <entry name> <out>".into()),
    };
    let bytes = std::fs::read(path).map_err(|e| format!("{path}: {e}"))?;
    let arena = DecodeArena::new();
    let policy = DecodePolicy { limits: ResourceLimits::service() };
    let (ctx, root) = DecodeContext::from_root_bytes(&bytes, &arena, &policy).map_err(|e| e.to_string())?;
    let snap = cadmpeg_container::ArchiveSnapshot::new(&ctx, root).map_err(|e| e.to_string())?;
    let view = snap.open(&ctx, name).map_err(|e| format!("{name}: {e}"))?;
    std::fs::write(out, view.window()).map_err(|e| format!("{out}: {e}"))
}

fn run() -> Result<(), String> {
    let a: Vec<String> = std::env::args().collect();
    if a.get(1).map(String::as_str) == Some("--version") {
        println!("f3d2sc-decode cadmpeg {}", env!("CADMPEG_COMMIT"));
        return Ok(());
    }
    if a.get(1).map(String::as_str) == Some("--entry") {
        return extract_entry(&a);
    }
    if a.get(1).map(String::as_str) == Some("--split") {
        return split_bodies(&a);
    }
    #[cfg(not(feature = "wire-omitted"))]
    if a.get(1).map(String::as_str) == Some("--state-split") {
        return split_state_bodies(&a);
    }
    if a.len() < 3 {
        return Err("usage: f3d2sc-decode <in.f3d> <out.ir.json> [out.step [body indices, 0-based: 0,2]] (also writes <out.ir.json>.streams/)".into());
    }
    let bytes = std::fs::read(&a[1]).map_err(|e| format!("{}: {e}", a[1]))?;
    // Upstream (since #4122) leaves out of `native.f3d` the source-backed records no neutral record
    // links to; the converter reads them (operand records, member timelines), so ask for them all.
    #[cfg(not(feature = "wire-omitted"))]
    let r = F3dCodec.decode_full_native(&mut std::io::Cursor::new(&bytes), &DecodeOptions::default());
    #[cfg(feature = "wire-omitted")]
    let r = F3dCodec.decode(&mut std::io::Cursor::new(&bytes), &DecodeOptions::default());
    let r = r.map_err(|e| e.to_string())?;
    let streams = std::path::PathBuf::from(format!("{}.streams", a[2]));
    extract_streams(&bytes, &streams)?;
    let losses: Vec<_> = r
        .report()
        .losses
        .iter()
        .map(|l| serde_json::json!({"code": l.code.to_string(), "severity": format!("{:?}", l.severity), "message": l.message}))
        .collect();
    let mut ir = serde_json::to_value(r.ir()).map_err(|e| e.to_string())?;
    if let Some(o) = ir.as_object_mut() {
        o.insert("decode_losses".into(), serde_json::Value::Array(losses));
        // The cadmpeg the converter was first written for (CADIR v10 arenas, fork f2sc/integration-2)
        // leaves the arenas the converter reads out of the v11 wire; the decoded model still holds
        // them. Upstream deleted them (#2787): the converter then reads `design` (ir_compat.py).
        #[cfg(feature = "wire-omitted")]
        {
            let omitted = r.ir().model.omitted_arenas_value().map_err(|e| e.to_string())?;
            o.insert("wire_omitted".into(), omitted);
        }
    }
    // F2SC_NO_GRAFT=1 leaves the archive as upstream states it (to measure upstream alone).
    #[cfg(not(feature = "wire-omitted"))]
    if std::env::var_os("F2SC_NO_GRAFT").is_none() {
        graft_member_evaluations(&bytes, &mut ir)?;
    }
    std::fs::write(&a[2], serde_json::to_vec(&ir).map_err(|e| e.to_string())?).map_err(|e| e.to_string())?;
    if let Some(step) = a.get(3) {
        // Optional fifth argument: the 0-based indices of the bodies to write ("2" or "0,3").
        let ir = match a.get(4) {
            Some(sel) => {
                let keep: Vec<usize> = sel.split(',').filter_map(|x| x.trim().parse().ok()).collect();
                keep_bodies(r.ir(), &keep)?
            }
            None => r.ir().clone(),
        };
        let plan = StepCodec::default()
            .plan(EncodeInput::new(&ir, None).with_target(TargetRequest::Explicit("ap214")))
            .or_else(|_| StepCodec::default().plan(EncodeInput::new(&ir, None).with_target(TargetRequest::Inherit)))
            .map_err(|e| format!("STEP plan: {e}"))?;
        let mut out = std::fs::File::create(step).map_err(|e| e.to_string())?;
        let rep = plan.write_to(&mut out).map_err(|e| format!("STEP write: {e}"))?;
        for l in &rep.losses {
            eprintln!("step: {:?}: {}", l.severity, l.message);
        }
    }
    Ok(())
}

/// The document with only the bodies at `keep` (0-based) and the topology they own.
fn keep_bodies(ir: &cadmpeg_ir::CadIr, keep: &[usize]) -> Result<cadmpeg_ir::CadIr, String> {
    keep_bodies_value(serde_json::to_value(ir).map_err(|e| e.to_string())?, keep)
}

/// Every string in a JSON value (object keys too).
fn strings_in<'a>(x: &'a serde_json::Value, out: &mut Vec<&'a str>) {
    use serde_json::Value;
    match x {
        Value::String(t) => out.push(t),
        Value::Array(a) => a.iter().for_each(|y| strings_in(y, out)),
        Value::Object(o) => o.iter().for_each(|(k, y)| {
            out.push(k);
            strings_in(y, out)
        }),
        _ => {}
    }
}

/// `keep_bodies` on the document already as JSON (so several subsets serialize it once).
fn keep_bodies_value(mut v: serde_json::Value, keep: &[usize]) -> Result<cadmpeg_ir::CadIr, String> {
    use serde_json::Value;
    use std::collections::HashSet;
    // CADIR v11 keeps the topology in `geometry`; the assembly structure stays in `model`.
    let topo_section = if v.get("geometry").is_some_and(Value::is_object) { "geometry" } else { "model" };
    if let Some(m) = v.get_mut("model").and_then(Value::as_object_mut) {
        for arena in ["occurrences", "joints", "assembly_joints", "product_definitions"] {
            if let Some(arr) = m.get_mut(arena).and_then(Value::as_array_mut) {
                arr.clear();
            }
        }
    }
    let model = v.get_mut(topo_section).and_then(Value::as_object_mut).ok_or("no model")?;
    let ids = |arr: &Value| -> Vec<String> {
        arr.as_array().into_iter().flatten().filter_map(|x| x.get("id").and_then(Value::as_str).map(str::to_string)).collect()
    };
    let s = |x: &Value, k: &str| x.get(k).and_then(Value::as_str).map(str::to_string);
    let bodies: Vec<Value> = model.get("bodies").and_then(Value::as_array).cloned().unwrap_or_default();
    let kept_bodies: HashSet<String> = bodies.iter().enumerate().filter(|(i, _)| keep.contains(i)).filter_map(|(_, b)| s(b, "id")).collect();
    let mut drop: HashSet<String> = ids(&Value::Array(bodies)).into_iter().filter(|i| !kept_bodies.contains(i)).collect();
    let regions = model.get("regions").cloned().unwrap_or(Value::Null);
    let mut kept_shells = HashSet::new();
    for r in regions.as_array().into_iter().flatten() {
        let mine = s(r, "body").is_some_and(|b| kept_bodies.contains(&b));
        let shells: Vec<String> = r.get("shells").and_then(Value::as_array).into_iter().flatten().filter_map(|x| x.as_str().map(str::to_string)).collect();
        if mine {
            kept_shells.extend(shells);
        } else {
            drop.extend(s(r, "id"));
            drop.extend(shells);
        }
    }
    let faces = model.get("faces").cloned().unwrap_or(Value::Null);
    for f in faces.as_array().into_iter().flatten() {
        if !s(f, "shell").is_some_and(|sh| kept_shells.contains(&sh)) {
            drop.extend(s(f, "id"));
            for l in f.get("loops").and_then(|l| l.get("loops")).and_then(Value::as_array).into_iter().flatten() {
                drop.extend(l.as_str().map(str::to_string));
            }
        }
    }
    let coedges = model.get("coedges").cloned().unwrap_or(Value::Null);
    let mut kept_edges = HashSet::new();
    for c in coedges.as_array().into_iter().flatten() {
        if s(c, "owner_loop").is_some_and(|l| drop.contains(&l)) {
            drop.extend(s(c, "id"));
        } else {
            kept_edges.extend(s(c, "edge"));
        }
    }
    let edges = model.get("edges").cloned().unwrap_or(Value::Null);
    let mut kept_vertices = HashSet::new();
    for e in edges.as_array().into_iter().flatten() {
        if s(e, "id").is_some_and(|i| kept_edges.contains(&i)) {
            // v11 keeps an edge's vertices under `ends`
            let ends = e.get("ends").unwrap_or(e);
            kept_vertices.extend(s(ends, "start"));
            kept_vertices.extend(s(ends, "end"));
        } else {
            drop.extend(s(e, "id"));
        }
    }
    let vertices = model.get("vertices").cloned().unwrap_or(Value::Null);
    for x in vertices.as_array().into_iter().flatten() {
        if !s(x, "id").is_some_and(|i| kept_vertices.contains(&i)) {
            drop.extend(s(x, "id"));
        }
    }
    // A subset is written as loose bodies: no assembly structure (occurrences, joints, product
    // definitions), so the STEP holds just the bodies.
    for arena in ["occurrences", "joints", "assembly_joints", "product_definitions"] {
        if let Some(arr) = model.get_mut(arena).and_then(Value::as_array_mut) {
            arr.clear();
        }
    }
    // Remove the dropped entities from every model arena, and records that name them.
    // A record names a dropped entity when one of its strings is that entity's id: one pass over
    // the record's strings with a set lookup (was a substring search per dropped id: quadratic).
    let refs_dropped = |x: &Value| -> bool {
        let mut st = Vec::new();
        strings_in(x, &mut st);
        st.iter().any(|t| drop.contains(*t))
    };
    for section in ["model", "geometry"] {
        let Some(sec) = v.get_mut(section).and_then(Value::as_object_mut) else { continue };
        for (arena, val) in sec.iter_mut() {
            if let Some(arr) = val.as_array_mut() {
                let topo = matches!(arena.as_str(), "bodies" | "regions" | "shells" | "faces" | "loops" | "coedges" | "edges" | "vertices");
                arr.retain(|x| {
                    let own = x.get("id").and_then(Value::as_str).is_some_and(|i| drop.contains(i));
                    if topo { !own } else { !own && !refs_dropped(x) }
                });
            }
        }
    }
    serde_json::from_value(v).map_err(|e| format!("filtered document: {e}"))
}

/// `--split <in.f3d> <out prefix> <indices, 0-based: 0,2,5>`: decode once and write each listed
/// body alone as `<out prefix>.<index>.step`. The converter imports bodies one by one; this
/// replaces one full decode per body. A body that fails is reported and skipped.
fn split_bodies(a: &[String]) -> Result<(), String> {
    let (path, prefix, sel) = match a {
        [_, _, p, o, s, ..] => (p, o, s),
        _ => return Err("usage: f3d2sc-decode --split <in.f3d> <out prefix> <body indices: 0,2,5>".into()),
    };
    let bytes = std::fs::read(path).map_err(|e| format!("{path}: {e}"))?;
    // Upstream (since #4122) leaves out of `native.f3d` the source-backed records no neutral record
    // links to; the converter reads them (operand records, member timelines), so ask for them all.
    #[cfg(not(feature = "wire-omitted"))]
    let r = F3dCodec.decode_full_native(&mut std::io::Cursor::new(&bytes), &DecodeOptions::default());
    #[cfg(feature = "wire-omitted")]
    let r = F3dCodec.decode(&mut std::io::Cursor::new(&bytes), &DecodeOptions::default());
    let r = r.map_err(|e| e.to_string())?;
    let whole = serde_json::to_value(r.ir()).map_err(|e| e.to_string())?;
    for k in sel.split(',').filter_map(|x| x.trim().parse::<usize>().ok()) {
        let out = format!("{prefix}.{k}.step");
        let res = keep_bodies_value(whole.clone(), &[k]).and_then(|ir| {
            let plan = StepCodec::default()
                .plan(EncodeInput::new(&ir, None).with_target(TargetRequest::Explicit("ap214")))
                .or_else(|_| StepCodec::default().plan(EncodeInput::new(&ir, None).with_target(TargetRequest::Inherit)))
                .map_err(|e| format!("STEP plan: {e}"))?;
            let mut f = std::fs::File::create(&out).map_err(|e| e.to_string())?;
            plan.write_to(&mut f).map_err(|e| format!("STEP write: {e}")).map(|_| ())
        });
        if let Err(e) = res {
            eprintln!("f3d2sc-decode: body {k}: {e}");
            let _ = std::fs::remove_file(&out);
        }
    }
    Ok(())
}

/// `--state-split <in.f3d> <evaluation id> <out prefix> <body ids: id1,id2>`: decode once, resolve
/// the stored state the evaluation states (cadmpeg's own state resolution, CADIR §5.4), and write
/// each listed body of that state alone as `<out prefix>.<k>.step`, k its 0-based place in the list.
/// The converter imports a Base Feature's bodies from the state after it when later features
/// change them (ISSUES B25). A body the state lacks, or that fails, is reported and skipped.
#[cfg(not(feature = "wire-omitted"))]
fn split_state_bodies(a: &[String]) -> Result<(), String> {
    let (path, eval, prefix, sel) = match a {
        [_, _, p, e, o, s, ..] => (p, e, o, s),
        _ => return Err("usage: f3d2sc-decode --state-split <in.f3d> <evaluation id> <out prefix> <body ids: a,b>".into()),
    };
    let bytes = std::fs::read(path).map_err(|e| format!("{path}: {e}"))?;
    let r = F3dCodec
        .decode_full_native(&mut std::io::Cursor::new(&bytes), &DecodeOptions::default())
        .map_err(|e| e.to_string())?;
    // The evaluations of an archive member are grafted in (as the IR the converter reads has them).
    let mut whole = serde_json::to_value(r.ir()).map_err(|e| e.to_string())?;
    if std::env::var_os("F2SC_NO_GRAFT").is_none() {
        graft_member_evaluations(&bytes, &mut whole)?;
    }
    let ir: cadmpeg_ir::CadIr = serde_json::from_value(whole).map_err(|e| format!("document: {e}"))?;
    let id: cadmpeg_ir::design::ids::EvaluationId =
        serde_json::from_value(serde_json::Value::String(eval.clone())).map_err(|e| format!("evaluation id: {e}"))?;
    let limits = cadmpeg_core::decode::ResourceLimits::service();
    let state = ir.resolved_evaluation_state(&id, &limits).map_err(|e| format!("state of {eval}: {e}"))?;
    let mut doc = ir.clone();
    doc.geometry = state.records().clone();
    let order: Vec<String> = doc.geometry.bodies.iter().map(|b| b.id.as_str().to_owned()).collect();
    let doc = serde_json::to_value(&doc).map_err(|e| e.to_string())?;
    for (k, body) in sel.split(',').map(str::trim).filter(|x| !x.is_empty()).enumerate() {
        let out = format!("{prefix}.{k}.step");
        let res = order
            .iter()
            .position(|b| b == body)
            .ok_or_else(|| "not a body of that state".to_string())
            .and_then(|i| keep_bodies_value(doc.clone(), &[i]))
            .and_then(|ir| {
                let plan = StepCodec::default()
                    .plan(EncodeInput::new(&ir, None).with_target(TargetRequest::Explicit("ap214")))
                    .or_else(|_| StepCodec::default().plan(EncodeInput::new(&ir, None).with_target(TargetRequest::Inherit)))
                    .map_err(|e| format!("STEP plan: {e}"))?;
                let mut f = std::fs::File::create(&out).map_err(|e| e.to_string())?;
                plan.write_to(&mut f).map_err(|e| format!("STEP write: {e}")).map(|_| ())
            });
        if let Err(e) = res {
            eprintln!("f3d2sc-decode: state body {body}: {e}");
            let _ = std::fs::remove_file(&out);
        }
    }
    Ok(())
}

/// A `.f3z` archive: the evaluations (the stored state after each timeline item) of each member
/// design, decoded alone, under the archive's identity prefix of that member.
///
/// Upstream cadmpeg states no evaluations for the members of an archive (the archive projection
/// charges `history.states-unread`; open PR #2914 walks member histories but, on main's stored-state
/// patch path, names their records without the member prefix, so every member history is refused).
/// A member's geometry in the archive is its own geometry decoded alone with every record id
/// prefixed `f3d:<member>@` (the root design's ids keep no prefix), so its evaluations carry over by
/// the same rewrite. A member whose evaluations the archive already states is left alone.
#[cfg(not(feature = "wire-omitted"))]
fn graft_member_evaluations(bytes: &[u8], ir: &mut serde_json::Value) -> Result<(), String> {
    use cadmpeg_core::decode::{DecodeArena, DecodeContext, DecodePolicy, ResourceLimits};
    use serde_json::Value;
    use std::collections::HashSet;
    let arena = DecodeArena::new();
    let policy = DecodePolicy { limits: ResourceLimits::service() };
    let Ok((ctx, root)) = DecodeContext::from_root_bytes(bytes, &arena, &policy) else { return Ok(()) };
    let Ok(snap) = cadmpeg_container::ArchiveSnapshot::new(&ctx, root) else { return Ok(()) };
    let members: Vec<String> =
        snap.entries().iter().map(|e| e.name.clone()).filter(|n| n.ends_with(".f3d") && !n.contains('/')).collect();
    if members.is_empty() {
        return Ok(()); // a single design, not an archive
    }
    let ids_of = |v: &Value, arena: &str| -> HashSet<String> {
        v.pointer(&format!("/design/{arena}"))
            .and_then(Value::as_array)
            .into_iter()
            .flatten()
            .filter_map(|x| x.get("id").and_then(Value::as_str).map(str::to_owned))
            .collect()
    };
    let features = ids_of(ir, "features");
    let stated = ids_of(ir, "evaluations");
    let mut notes = Vec::new();
    let mut grafted = Vec::new();
    for name in members {
        let Ok(view) = snap.open(&ctx, &name) else { continue };
        let member = match F3dCodec.decode(&mut std::io::Cursor::new(view.window()), &DecodeOptions::default()) {
            Ok(r) => r,
            Err(e) => {
                notes.push(format!("member {name}: not decoded alone: {e}"));
                continue;
            }
        };
        let mut v = serde_json::to_value(member.ir()).map_err(|e| e.to_string())?;
        let own = ids_of(&v, "features");
        let prefixed = |id: &str, p: &str| id.strip_prefix("f3d:").map(|rest| format!("f3d:{p}{rest}"));
        // The member's prefix in the archive: `<member>@`, or none for the root design.
        let prefix = [format!("{name}@"), String::new()]
            .into_iter()
            .find(|p| own.iter().any(|id| prefixed(id, p).is_some_and(|x| features.contains(&x))));
        let Some(prefix) = prefix else {
            notes.push(format!("member {name}: none of its features is in the archive"));
            continue;
        };
        let Some(Value::Array(evals)) = v.pointer_mut("/design/evaluations").map(Value::take) else { continue };
        if evals.is_empty() {
            continue;
        }
        let mut evals = Value::Array(evals);
        rewrite_ids(&mut evals, &prefix);
        let evals = match evals {
            Value::Array(e) => e,
            _ => unreachable!(),
        };
        if evals.iter().any(|e| e.get("id").and_then(Value::as_str).is_some_and(|id| stated.contains(id))) {
            continue; // the archive states this member already
        }
        notes.push(format!("member {name}: {} evaluation(s) taken from the member decoded alone", evals.len()));
        grafted.extend(evals);
    }
    if let Some(Value::Array(e)) = ir.pointer_mut("/design/evaluations") {
        e.extend(grafted);
    }
    if let Some(Value::Array(l)) = ir.get_mut("decode_losses") {
        for n in notes {
            l.push(serde_json::json!({"code": "f2sc/member-evaluations", "severity": "Info", "message": n}));
        }
    }
    Ok(())
}

/// Every string in `v` that is an `f3d:` identity, prefixed `f3d:<prefix>`.
#[cfg(not(feature = "wire-omitted"))]
fn rewrite_ids(v: &mut serde_json::Value, prefix: &str) {
    use serde_json::Value;
    if prefix.is_empty() {
        return;
    }
    match v {
        Value::String(s) => {
            if let Some(rest) = s.strip_prefix("f3d:") {
                *s = format!("f3d:{prefix}{rest}");
            }
        }
        Value::Array(a) => a.iter_mut().for_each(|x| rewrite_ids(x, prefix)),
        Value::Object(o) => o.values_mut().for_each(|x| rewrite_ids(x, prefix)),
        _ => {}
    }
}

fn main() -> ExitCode {
    match run() {
        Ok(()) => ExitCode::SUCCESS,
        Err(e) => {
            eprintln!("f3d2sc-decode: {e}");
            ExitCode::FAILURE
        }
    }
}
