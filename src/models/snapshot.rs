use std::collections::{BTreeMap, BTreeSet};

use serde::{Deserialize, Serialize};

use super::{ArtifactReport, Diagnostic, StageReport};

pub const SNAPSHOT_SCHEMA_VERSION: u32 = 1;

#[derive(Clone, Copy, Debug, Default, Eq, Ord, PartialEq, PartialOrd, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum Engine {
    Cs2,
    Csgo,
    Shared,
    #[default]
    Unknown,
}

#[derive(Clone, Copy, Debug, Eq, Ord, PartialEq, PartialOrd, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum SymbolKind {
    Module,
    Class,
    Struct,
    Enum,
    EnumMember,
    Function,
    Method,
    Field,
    Pattern,
    Offset,
    Interface,
    VTable,
    VTableMethod,
    Entity,
    Weapon,
    GameEvent,
    EventKey,
    ProtobufMessage,
    ProtobufField,
    ConVar,
    Button,
    Unknown,
}

#[derive(Clone, Copy, Debug, Default, Eq, PartialEq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum EvidenceStatus {
    Verified,
    Derived,
    Probable,
    Unresolved,
    Conflicting,
    #[default]
    Unknown,
}

#[derive(Clone, Copy, Debug, Default, Eq, Ord, PartialEq, PartialOrd, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum SourceKind {
    LiveProcess,
    GeneratedArtifact,
    SourceRepository,
    Curated,
    #[default]
    Unknown,
}

#[derive(Clone, Debug, Default, Eq, PartialEq, Serialize, Deserialize)]
pub struct SourceRef {
    pub id: String,
    pub kind: SourceKind,
    pub engine: Engine,
    pub path: String,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub line_start: Option<u32>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub line_end: Option<u32>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub revision: Option<String>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub build: Option<u32>,
}

#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct SymbolAddress {
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub rva: Option<u64>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub va: Option<u64>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub size: Option<u64>,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Symbol {
    pub id: String,
    pub kind: SymbolKind,
    pub engine: Engine,
    pub name: String,
    pub normalized_name: String,
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub namespace: String,
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub module: String,
    pub status: EvidenceStatus,
    #[serde(default)]
    pub address: SymbolAddress,
    #[serde(default, skip_serializing_if = "BTreeMap::is_empty")]
    pub attributes: BTreeMap<String, serde_json::Value>,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub sources: Vec<SourceRef>,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub evidence: Vec<Diagnostic>,
}

#[derive(Clone, Copy, Debug, Eq, Ord, PartialEq, PartialOrd, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum RelationKind {
    Inherits,
    Contains,
    UsesType,
    Calls,
    References,
    Owns,
    ResolvedByPattern,
    UsesOffset,
    UsesInterface,
    UsesVTableSlot,
    ControllerToPawn,
    PawnToWeaponServices,
    ActiveWeapon,
    Cs2Equivalent,
    CsgoEquivalent,
    SplitInto,
    MergedFrom,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct Relation {
    pub from: String,
    pub to: String,
    pub kind: RelationKind,
    pub status: EvidenceStatus,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub sources: Vec<SourceRef>,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub evidence: Vec<Diagnostic>,
}

#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct Conflict {
    pub key: String,
    pub symbol_ids: Vec<String>,
    pub reason: String,
}

#[derive(Clone, Debug, Default, Serialize, Deserialize)]
pub struct ModuleReceipt {
    pub name: String,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub size: Option<u64>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub timestamp: Option<u64>,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub hash: Option<String>,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
pub struct SdkSnapshot {
    pub schema_version: u32,
    pub analyzer_version: String,
    pub generated_at: String,
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub build: Option<u32>,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub modules: Vec<ModuleReceipt>,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub symbols: Vec<Symbol>,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub relations: Vec<Relation>,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub conflicts: Vec<Conflict>,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub stages: Vec<StageReport>,
    #[serde(default, skip_serializing_if = "Vec::is_empty")]
    pub artifacts: Vec<ArtifactReport>,
}

impl SdkSnapshot {
    pub fn new(analyzer_version: impl Into<String>, generated_at: impl Into<String>) -> Self {
        Self {
            schema_version: SNAPSHOT_SCHEMA_VERSION,
            analyzer_version: analyzer_version.into(),
            generated_at: generated_at.into(),
            build: None,
            modules: Vec::new(),
            symbols: Vec::new(),
            relations: Vec::new(),
            conflicts: Vec::new(),
            stages: Vec::new(),
            artifacts: Vec::new(),
        }
    }

    pub fn validate(&self) -> Result<(), Vec<String>> {
        let mut errors = Vec::new();
        if self.schema_version != SNAPSHOT_SCHEMA_VERSION {
            errors.push(format!(
                "unsupported snapshot schema {}",
                self.schema_version
            ));
        }
        let mut ids = BTreeSet::new();
        for symbol in &self.symbols {
            if symbol.id.is_empty() {
                errors.push(format!("symbol '{}' has an empty id", symbol.name));
            } else if !ids.insert(symbol.id.as_str()) {
                errors.push(format!("duplicate symbol id '{}'", symbol.id));
            }
        }
        for relation in &self.relations {
            if !ids.contains(relation.from.as_str()) {
                errors.push(format!(
                    "relation references missing source '{}'",
                    relation.from
                ));
            }
            if !ids.contains(relation.to.as_str()) {
                errors.push(format!(
                    "relation references missing target '{}'",
                    relation.to
                ));
            }
        }
        if errors.is_empty() {
            Ok(())
        } else {
            Err(errors)
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn symbol(id: &str) -> Symbol {
        Symbol {
            id: id.into(),
            kind: SymbolKind::Class,
            engine: Engine::Cs2,
            name: id.into(),
            normalized_name: id.into(),
            namespace: String::new(),
            module: "client.dll".into(),
            status: EvidenceStatus::Verified,
            address: SymbolAddress::default(),
            attributes: BTreeMap::new(),
            sources: Vec::new(),
            evidence: Vec::new(),
        }
    }

    #[test]
    fn snapshot_roundtrip_and_relations_validate() {
        let mut snapshot = SdkSnapshot::new("test", "2026-08-25T00:00:00Z");
        snapshot.symbols.push(symbol("controller"));
        snapshot.symbols.push(symbol("pawn"));
        snapshot.relations.push(Relation {
            from: "controller".into(),
            to: "pawn".into(),
            kind: RelationKind::ControllerToPawn,
            status: EvidenceStatus::Verified,
            sources: Vec::new(),
            evidence: Vec::new(),
        });
        snapshot.validate().unwrap();
        let json = serde_json::to_string(&snapshot).unwrap();
        let restored: SdkSnapshot = serde_json::from_str(&json).unwrap();
        restored.validate().unwrap();
        assert_eq!(restored.relations.len(), 1);
    }

    #[test]
    fn duplicate_ids_and_dangling_relations_fail() {
        let mut snapshot = SdkSnapshot::new("test", "now");
        snapshot.symbols.push(symbol("same"));
        snapshot.symbols.push(symbol("same"));
        snapshot.relations.push(Relation {
            from: "same".into(),
            to: "missing".into(),
            kind: RelationKind::References,
            status: EvidenceStatus::Derived,
            sources: Vec::new(),
            evidence: Vec::new(),
        });
        let errors = snapshot.validate().unwrap_err();
        assert!(errors.iter().any(|e| e.contains("duplicate symbol id")));
        assert!(errors.iter().any(|e| e.contains("missing target")));
    }
}
