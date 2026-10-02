use std::collections::{BTreeMap, BTreeSet};

use serde_json::json;

use crate::analysis::{AnalysisResult, ProtobufMap};
use crate::patterns::PatternReport;

use super::{
    Diagnostic, DiagnosticLevel, Engine, EvidenceStatus, Relation, RelationKind, SdkSnapshot,
    SourceKind, SourceRef, StageReport, StageStatus, Symbol, SymbolAddress, SymbolKind,
};

pub struct SnapshotInputs<'a> {
    pub generated_at: &'a str,
    pub analyzer_version: &'a str,
    pub build: Option<u32>,
    pub analysis: Option<&'a AnalysisResult>,
    pub patterns: Option<&'a PatternReport>,
    pub protobufs: &'a ProtobufMap,
    pub offsets_ok: bool,
    pub patterns_ok: bool,
}

#[derive(Default)]
struct SnapshotBuilder {
    symbols: Vec<Symbol>,
    relations: Vec<Relation>,
    ids: BTreeSet<String>,
}

impl SnapshotBuilder {
    fn push(&mut self, mut symbol: Symbol) -> String {
        let base = symbol.id.clone();
        let mut id = base.clone();
        let mut suffix = 2u32;
        while !self.ids.insert(id.clone()) {
            id = format!("{base}:{suffix}");
            suffix += 1;
        }
        symbol.id = id.clone();
        self.symbols.push(symbol);
        id
    }

    fn relation(&mut self, from: &str, to: &str, kind: RelationKind, source: SourceRef) {
        self.relations.push(Relation {
            from: from.to_string(),
            to: to.to_string(),
            kind,
            status: EvidenceStatus::Derived,
            sources: vec![source],
            evidence: Vec::new(),
        });
    }
}

pub fn build_snapshot(inputs: SnapshotInputs<'_>) -> SdkSnapshot {
    let mut snapshot = SdkSnapshot::new(inputs.analyzer_version, inputs.generated_at);
    snapshot.build = inputs.build;
    let mut builder = SnapshotBuilder::default();

    let mut module_ids = BTreeMap::<String, String>::new();
    let mut ensure_module = |name: &str, builder: &mut SnapshotBuilder| -> String {
        if let Some(id) = module_ids.get(name) {
            return id.clone();
        }
        let source = live_source(name, inputs.build);
        let id = builder.push(symbol(
            SymbolKind::Module,
            name,
            name,
            EvidenceStatus::Verified,
            source,
            None,
        ));
        module_ids.insert(name.to_string(), id.clone());
        id
    };

    if let Some(analysis) = inputs.analysis {
        for (module, entries) in &analysis.interfaces {
            let module_id = ensure_module(module, &mut builder);
            for (name, entry) in entries {
                let mut item = symbol(
                    SymbolKind::Interface,
                    name,
                    module,
                    EvidenceStatus::Verified,
                    live_source(module, inputs.build),
                    Some(entry.rva as u64),
                );
                item.attributes
                    .insert("needs_deref".into(), json!(entry.needs_deref));
                let id = builder.push(item);
                builder.relation(
                    &module_id,
                    &id,
                    RelationKind::Contains,
                    live_source(module, inputs.build),
                );
            }
        }

        for (module, entries) in &analysis.offsets {
            let module_id = ensure_module(module, &mut builder);
            for (name, rva) in entries {
                let id = builder.push(symbol(
                    SymbolKind::Offset,
                    name,
                    module,
                    EvidenceStatus::Verified,
                    live_source(module, inputs.build),
                    Some(*rva as u64),
                ));
                builder.relation(
                    &module_id,
                    &id,
                    RelationKind::Contains,
                    live_source(module, inputs.build),
                );
            }
        }

        for (module, (classes, enums)) in &analysis.schemas {
            let module_id = ensure_module(module, &mut builder);
            let mut class_ids = BTreeMap::new();
            for class in classes {
                let mut class_symbol = symbol(
                    SymbolKind::Class,
                    &class.name,
                    module,
                    EvidenceStatus::Verified,
                    live_source(module, inputs.build),
                    None,
                );
                class_symbol.address.size = Some(class.size as u64);
                class_symbol
                    .attributes
                    .insert("alignment".into(), json!(class.alignment));
                let class_id = builder.push(class_symbol);
                class_ids.insert(class.name.as_str(), class_id.clone());
                builder.relation(
                    &module_id,
                    &class_id,
                    RelationKind::Contains,
                    live_source(module, inputs.build),
                );
                for field in &class.fields {
                    let mut field_symbol = symbol(
                        SymbolKind::Field,
                        &field.name,
                        module,
                        EvidenceStatus::Verified,
                        live_source(module, inputs.build),
                        None,
                    );
                    field_symbol.namespace = class.name.clone();
                    field_symbol
                        .attributes
                        .insert("type".into(), json!(field.type_name));
                    field_symbol
                        .attributes
                        .insert("offset".into(), json!(field.offset));
                    field_symbol
                        .attributes
                        .insert("metadata".into(), json!(field.metadata));
                    let field_id = builder.push(field_symbol);
                    builder.relation(
                        &class_id,
                        &field_id,
                        RelationKind::Contains,
                        live_source(module, inputs.build),
                    );
                }
            }
            for class in classes {
                if let Some(parent) = class.parent_name.as_deref()
                    && let (Some(child_id), Some(parent_id)) =
                        (class_ids.get(class.name.as_str()), class_ids.get(parent))
                {
                    builder.relation(
                        child_id,
                        parent_id,
                        RelationKind::Inherits,
                        live_source(module, inputs.build),
                    );
                }
            }
            for en in enums {
                let mut enum_symbol = symbol(
                    SymbolKind::Enum,
                    &en.name,
                    module,
                    EvidenceStatus::Verified,
                    live_source(module, inputs.build),
                    None,
                );
                enum_symbol
                    .attributes
                    .insert("alignment".into(), json!(en.alignment));
                enum_symbol.attributes.insert("size".into(), json!(en.size));
                let enum_id = builder.push(enum_symbol);
                builder.relation(
                    &module_id,
                    &enum_id,
                    RelationKind::Contains,
                    live_source(module, inputs.build),
                );
                for member in &en.members {
                    let mut member_symbol = symbol(
                        SymbolKind::EnumMember,
                        &member.name,
                        module,
                        EvidenceStatus::Verified,
                        live_source(module, inputs.build),
                        None,
                    );
                    member_symbol.namespace = en.name.clone();
                    member_symbol
                        .attributes
                        .insert("value".into(), json!(member.value));
                    member_symbol
                        .attributes
                        .insert("metadata".into(), json!(member.metadata));
                    let member_id = builder.push(member_symbol);
                    builder.relation(
                        &enum_id,
                        &member_id,
                        RelationKind::Contains,
                        live_source(module, inputs.build),
                    );
                }
            }
        }

        for (module, interfaces) in &analysis.vtables {
            let module_id = ensure_module(module, &mut builder);
            for (name, table) in interfaces {
                let mut table_symbol = symbol(
                    SymbolKind::VTable,
                    name,
                    module,
                    EvidenceStatus::Verified,
                    live_source(module, inputs.build),
                    Some(table.vtable_rva),
                );
                if let Some(rtti) = &table.rtti_class {
                    table_symbol
                        .attributes
                        .insert("rtti_class".into(), json!(rtti));
                }
                table_symbol
                    .attributes
                    .insert("method_count".into(), json!(table.methods.len()));
                if table.synthetic {
                    table_symbol
                        .attributes
                        .insert("synthetic".into(), json!(true));
                }
                let table_id = builder.push(table_symbol);
                builder.relation(
                    &module_id,
                    &table_id,
                    RelationKind::Contains,
                    live_source(module, inputs.build),
                );
                // RTTI-swept tables are recorded at table level only: emitting
                // 400k method symbols+relations blew snapshot.json to 480MB
                // (over GitHub's push limit). The live-walked interfaces keep
                // their full method detail; vtables.json still has everything.
                if table.synthetic {
                    continue;
                }
                for (slot, method) in table.methods.iter().enumerate() {
                    let method_name = method
                        .name
                        .clone()
                        .unwrap_or_else(|| format!("method_{slot}"));
                    let mut method_symbol = symbol(
                        SymbolKind::VTableMethod,
                        &method_name,
                        &method.module,
                        if method.name.is_some() {
                            EvidenceStatus::Derived
                        } else {
                            EvidenceStatus::Unresolved
                        },
                        live_source(&method.module, inputs.build),
                        Some(method.rva),
                    );
                    method_symbol.namespace = name.clone();
                    method_symbol.attributes.insert("slot".into(), json!(slot));
                    let method_id = builder.push(method_symbol);
                    builder.relation(
                        &table_id,
                        &method_id,
                        RelationKind::Contains,
                        live_source(module, inputs.build),
                    );
                }
            }
        }

        let client_id = ensure_module("client.dll", &mut builder);
        for (name, address) in &analysis.buttons {
            let mut button = symbol(
                SymbolKind::Button,
                name,
                "client.dll",
                EvidenceStatus::Verified,
                live_source("client.dll", inputs.build),
                None,
            );
            button
                .attributes
                .insert("address".into(), json!(*address as u64));
            let id = builder.push(button);
            builder.relation(
                &client_id,
                &id,
                RelationKind::Contains,
                live_source("client.dll", inputs.build),
            );
        }
    }

    if let Some(patterns) = inputs.patterns {
        for hit in &patterns.hits {
            let module_id = ensure_module(&hit.module, &mut builder);
            let mut pattern = symbol(
                SymbolKind::Pattern,
                &hit.name,
                &hit.module,
                if hit.found {
                    EvidenceStatus::Verified
                } else {
                    EvidenceStatus::Unresolved
                },
                SourceRef {
                    id: format!("pattern-db:{}:{}", hit.module, normalize(&hit.name)),
                    kind: SourceKind::Curated,
                    engine: Engine::Cs2,
                    path: "src/patterns/database.rs".into(),
                    line_start: None,
                    line_end: None,
                    revision: None,
                    build: inputs.build,
                },
                hit.rva,
            );
            pattern
                .attributes
                .insert("pattern".into(), json!(hit.pattern));
            pattern
                .attributes
                .insert("resolve".into(), json!(hit.resolve));
            pattern
                .attributes
                .insert("matches".into(), json!(hit.matches));
            pattern.attributes.insert("found".into(), json!(hit.found));
            if let Some(prototype) = &hit.prototype {
                pattern
                    .attributes
                    .insert("prototype".into(), json!(prototype));
            }
            if let Some(synth) = &hit.pattern_synth {
                pattern
                    .attributes
                    .insert("pattern_synth".into(), json!(synth));
            }
            if let Some(error) = &hit.error {
                pattern.evidence.push(Diagnostic {
                    level: DiagnosticLevel::Error,
                    category: "patterns".into(),
                    message: error.clone(),
                    source: Some("src/patterns/database.rs".into()),
                });
            }
            let pattern_id = builder.push(pattern);
            builder.relation(
                &module_id,
                &pattern_id,
                RelationKind::Contains,
                live_source(&hit.module, inputs.build),
            );
            if hit.found && hit.prototype.is_some() {
                let function_id = builder.push(symbol(
                    SymbolKind::Function,
                    &hit.name,
                    &hit.module,
                    EvidenceStatus::Derived,
                    live_source(&hit.module, inputs.build),
                    hit.rva,
                ));
                builder.relation(
                    &function_id,
                    &pattern_id,
                    RelationKind::ResolvedByPattern,
                    live_source(&hit.module, inputs.build),
                );
            }
        }
    }

    for (module, messages) in inputs.protobufs {
        let module_id = ensure_module(module, &mut builder);
        for message in messages {
            let mut message_symbol = symbol(
                SymbolKind::ProtobufMessage,
                &message.name,
                module,
                EvidenceStatus::Derived,
                live_source(module, inputs.build),
                None,
            );
            message_symbol.address.size = Some(message.size as u64);
            if let Some(offset) = message.has_bits_offset {
                message_symbol
                    .attributes
                    .insert("has_bits_offset".into(), json!(offset));
            }
            let message_id = builder.push(message_symbol);
            builder.relation(
                &module_id,
                &message_id,
                RelationKind::Contains,
                live_source(module, inputs.build),
            );
            for field in &message.fields {
                let mut field_symbol = symbol(
                    SymbolKind::ProtobufField,
                    &field.name,
                    module,
                    EvidenceStatus::Derived,
                    live_source(module, inputs.build),
                    None,
                );
                field_symbol.namespace = message.name.clone();
                field_symbol
                    .attributes
                    .insert("number".into(), json!(field.number));
                field_symbol
                    .attributes
                    .insert("offset".into(), json!(field.offset));
                field_symbol
                    .attributes
                    .insert("label".into(), json!(field.label));
                field_symbol
                    .attributes
                    .insert("protobuf_type".into(), json!(field.ty));
                if !field.type_name.is_empty() {
                    field_symbol
                        .attributes
                        .insert("type_name".into(), json!(field.type_name));
                }
                let field_id = builder.push(field_symbol);
                builder.relation(
                    &message_id,
                    &field_id,
                    RelationKind::Contains,
                    live_source(module, inputs.build),
                );
            }
        }
    }

    snapshot.symbols = builder.symbols;
    snapshot.relations = builder.relations;
    snapshot.stages = stage_reports(&inputs, &snapshot);
    snapshot
}

fn stage_reports(inputs: &SnapshotInputs<'_>, snapshot: &SdkSnapshot) -> Vec<StageReport> {
    let mut stages = Vec::new();
    let mut analysis_counts = BTreeMap::new();
    analysis_counts.insert("symbols".into(), snapshot.symbols.len() as u64);
    analysis_counts.insert("relations".into(), snapshot.relations.len() as u64);
    stages.push(StageReport {
        name: "analysis".into(),
        status: if inputs.analysis.is_none() {
            StageStatus::Failed
        } else if inputs.offsets_ok {
            StageStatus::Passed
        } else {
            StageStatus::Partial
        },
        counts: analysis_counts,
        diagnostics: Vec::new(),
    });

    let mut pattern_counts = BTreeMap::new();
    if let Some(patterns) = inputs.patterns {
        pattern_counts.insert("found".into(), patterns.found as u64);
        pattern_counts.insert("total".into(), patterns.total as u64);
    }
    stages.push(StageReport {
        name: "patterns".into(),
        status: if inputs.patterns.is_none() {
            StageStatus::Failed
        } else if inputs.patterns_ok {
            StageStatus::Passed
        } else {
            StageStatus::Partial
        },
        counts: pattern_counts,
        diagnostics: Vec::new(),
    });

    let mut proto_counts = BTreeMap::new();
    proto_counts.insert(
        "messages".into(),
        inputs.protobufs.values().map(Vec::len).sum::<usize>() as u64,
    );
    stages.push(StageReport {
        name: "protobufs".into(),
        status: if inputs.protobufs.is_empty() {
            StageStatus::Partial
        } else {
            StageStatus::Passed
        },
        counts: proto_counts,
        diagnostics: Vec::new(),
    });
    stages
}

fn symbol(
    kind: SymbolKind,
    name: &str,
    module: &str,
    status: EvidenceStatus,
    source: SourceRef,
    rva: Option<u64>,
) -> Symbol {
    Symbol {
        id: format!(
            "{}:{}:{}:{}",
            engine_key(source.engine),
            kind_key(kind),
            normalize(module),
            normalize(name)
        ),
        kind,
        engine: source.engine,
        name: name.to_string(),
        normalized_name: normalize(name),
        namespace: String::new(),
        module: module.to_string(),
        status,
        address: SymbolAddress {
            rva,
            va: None,
            size: None,
        },
        attributes: BTreeMap::new(),
        sources: vec![source],
        evidence: Vec::new(),
    }
}

fn live_source(module: &str, build: Option<u32>) -> SourceRef {
    SourceRef {
        id: format!("live:cs2:{}", normalize(module)),
        kind: SourceKind::LiveProcess,
        engine: Engine::Cs2,
        path: module.to_string(),
        line_start: None,
        line_end: None,
        revision: None,
        build,
    }
}

fn normalize(value: &str) -> String {
    value
        .chars()
        .map(|c| {
            if c.is_ascii_alphanumeric() {
                c.to_ascii_lowercase()
            } else {
                '_'
            }
        })
        .collect::<String>()
        .trim_matches('_')
        .to_string()
}

fn engine_key(engine: Engine) -> &'static str {
    match engine {
        Engine::Cs2 => "cs2",
        Engine::Csgo => "csgo",
        Engine::Shared => "shared",
        Engine::Unknown => "unknown",
    }
}

fn kind_key(kind: SymbolKind) -> &'static str {
    match kind {
        SymbolKind::Module => "module",
        SymbolKind::Class => "class",
        SymbolKind::Struct => "struct",
        SymbolKind::Enum => "enum",
        SymbolKind::EnumMember => "enum_member",
        SymbolKind::Function => "function",
        SymbolKind::Method => "method",
        SymbolKind::Field => "field",
        SymbolKind::Pattern => "pattern",
        SymbolKind::Offset => "offset",
        SymbolKind::Interface => "interface",
        SymbolKind::VTable => "vtable",
        SymbolKind::VTableMethod => "vtable_method",
        SymbolKind::Entity => "entity",
        SymbolKind::Weapon => "weapon",
        SymbolKind::GameEvent => "game_event",
        SymbolKind::EventKey => "event_key",
        SymbolKind::ProtobufMessage => "protobuf_message",
        SymbolKind::ProtobufField => "protobuf_field",
        SymbolKind::ConVar => "convar",
        SymbolKind::Button => "button",
        SymbolKind::Unknown => "unknown",
    }
}
