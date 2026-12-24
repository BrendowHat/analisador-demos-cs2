use ahash::AHashMap as _A;
use js_sys::{Array, Float32Array, Object, Reflect, Uint32Array};
use parser::first_pass::parser_settings::{rm_user_friendly_names, ParserInputs};
use parser::parse_demo::{DemoOutput, Parser, ParsingMode::ForceSingleThreaded};
use parser::second_pass::parser_settings::create_huffman_lookup_table;
use parser::second_pass::variants::VarVec;
use std::collections::HashMap;
use std::sync::Arc;
use wasm_bindgen::prelude::*;

fn set(o: &Object, k: &str, v: &JsValue) { let _ = Reflect::set(o, &JsValue::from_str(k), v); }
fn strs(v: Vec<JsValue>) -> Vec<String> { v.iter().filter_map(|s| s.as_string()).collect() }
fn er<E: std::fmt::Display>(e: E) -> JsError { JsError::new(&format!("{}", e)) }

fn dict<I: Iterator<Item = Option<String>>>(it: I) -> JsValue {
    let mut m: HashMap<String, u32> = HashMap::new(); let d = Array::new(); let mut c: Vec<u32> = vec![];
    for s in it { c.push(match s { None => u32::MAX, Some(s) => { let n = m.len() as u32; *m.entry(s).or_insert_with_key(|k| { d.push(&JsValue::from_str(k)); n }) } }); }
    let o = Object::new(); set(&o, "c", &Uint32Array::from(&c[..])); set(&o, "d", &d); o.into()
}
fn f32s<I: Iterator<Item = Option<f32>>>(it: I) -> JsValue { let v: Vec<f32> = it.map(|x| x.unwrap_or(f32::NAN)).collect(); Float32Array::from(&v[..]).into() }

fn cols(out: &DemoOutput) -> JsValue {
    let o = Object::new();
    for p in &out.prop_controller.prop_infos {
        let c = match out.df.get(&p.id).and_then(|c| c.data.as_ref()) { Some(c) => c, None => continue };
        let v = match c {
            VarVec::F32(v) => f32s(v.iter().cloned()),
            VarVec::I32(v) => f32s(v.iter().map(|x| x.map(|x| x as f32))),
            VarVec::U32(v) => f32s(v.iter().map(|x| x.map(|x| x as f32))),
            VarVec::Bool(v) => f32s(v.iter().map(|x| x.map(|x| x as u8 as f32))),
            VarVec::U64(v) => dict(v.iter().map(|x| x.map(|x| x.to_string()))),
            VarVec::StrDict(v) => dict(v.iter().map(|x| x.map(|x| x.to_string()))),
            VarVec::String(v) => dict(v.iter().cloned()),
            VarVec::StringVec(v) => dict(v.iter().map(|x| Some(x.join("|")))),
            _ => continue,
        };
        set(&o, &p.prop_friendly_name, &v);
    }
    o.into()
}

#[wasm_bindgen]
pub struct Demo { bytes: Vec<u8> }

#[wasm_bindgen]
impl Demo {
    #[wasm_bindgen(constructor)]
    pub fn new(bytes: Vec<u8>) -> Demo { console_error_panic_hook::set_once(); Demo { bytes } }
    fn run(&self, props: Vec<String>, other: Vec<String>, events: Vec<String>, ticks: Vec<i32>, nades: bool, ents: bool, header: bool) -> Result<DemoOutput, JsError> {
        let rp = rm_user_friendly_names(&props).map_err(er)?; let ro = rm_user_friendly_names(&other).map_err(er)?;
        let mut m = _A::default();
        for (r, u) in rp.iter().zip(&props).chain(ro.iter().zip(&other)) { m.insert(r.clone(), u.clone()); }
        let huf = Arc::new(create_huffman_lookup_table());
        let s = ParserInputs { wanted_players: vec![], real_name_to_og_name: m.into(), wanted_player_props: rp, wanted_other_props: ro, wanted_events: events, parse_ents: ents, wanted_ticks: ticks, parse_projectiles: nades, only_header: header, list_props: false, only_convars: false, huffman_lookup_table: &huf, order_by_steamid: false, wanted_prop_states: _A::default().into(), fallback_bytes: None, parse_grenades: false, parse_weapons: false, vector_props_as_lists: false };
        Parser::new(s, ForceSingleThreaded).parse_demo(&self.bytes).map_err(er)
    }
    pub fn header(&self) -> Result<JsValue, JsError> {
        let o = Object::new(); let r = self.run(vec![], vec![], vec![], vec![], false, false, true)?;
        for (k, v) in r.header.unwrap_or_default() { set(&o, &k, &JsValue::from_str(&v)); } Ok(o.into())
    }
    pub fn events(&self, names: Vec<JsValue>, props: Vec<JsValue>, other: Vec<JsValue>) -> Result<JsValue, JsError> {
        let r = self.run(strs(props), strs(other), strs(names), vec![], false, true, false)?;
        serde_wasm_bindgen::to_value(&r.game_events).map_err(er)
    }
    pub fn grenades(&self) -> Result<JsValue, JsError> { Ok(cols(&self.run(vec![], vec![], vec![], vec![], true, true, false)?)) }
    pub fn ticks(&self, props: Vec<JsValue>, ticks: Vec<i32>) -> Result<JsValue, JsError> { Ok(cols(&self.run(strs(props), vec![], vec![], ticks, false, true, false)?)) }
}
