//! Renderizador da maquete (fframes, só processador).
//! uso: ffmaquete <cena.glb> <quadros.json> <pasta de saída> [primeiro] [último] [passo]
//! cena.glb: toda a geometria e as texturas, cada objeto com nome. quadros.json: por quadro, a pose dos nós que saíram do
//! repouso, a câmera e as luzes; "nomes" traz o acabamento por nó (verniz, espelho). Feito por maquete/cena.py.
//! Quadro já renderizado é pulado: dá para retomar.
use fframes_three_d::*;
use serde_json::Value;

fn f(v: &Value) -> f32 { v.as_f64().unwrap_or(0.0) as f32 }
fn ou(v: &Value, padrao: f32) -> f32 { v.as_f64().map_or(padrao, |x| x as f32) }
fn v3(v: &Value) -> Vec3 { vec3(f(&v[0]), f(&v[1]), f(&v[2])) }
fn cor(v: &Value) -> Rgb { Rgb::linear(f(&v[0]), f(&v[1]), f(&v[2])) }
type Pose = (Vec3, Quat, Vec3);

/// a pose de todos os nós animados no quadro: o repouso, com o que o quadro mudou
fn poses(q: &Value, repouso: &[Option<(NodeId, Pose)>]) -> Vec<Pose> {
    let mut p: Vec<Pose> = repouso.iter().map(|r| r.map_or((Vec3::ZERO, Quat::IDENTITY, Vec3::ZERO), |x| x.1)).collect();
    for n in q["n"].as_array().unwrap() {
        p[n[0].as_u64().unwrap() as usize] = (vec3(f(&n[1]), f(&n[2]), f(&n[3])), Quat::from_xyzw(f(&n[4]), f(&n[5]), f(&n[6]), f(&n[7])).normalize(), vec3(f(&n[8]), f(&n[9]), f(&n[10])));
    }
    p
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let j: Value = serde_json::from_slice(&std::fs::read(&a[2]).expect("quadros.json")).expect("json");
    let (w, h) = (j["w"].as_u64().unwrap() as u32, j["h"].as_u64().unwrap() as u32);
    let quadros = j["quadros"].as_array().unwrap();
    let de = a.get(4).and_then(|x| x.parse().ok()).unwrap_or(0usize);
    let ate = a.get(5).and_then(|x| x.parse().ok()).unwrap_or(quadros.len().saturating_sub(1)).min(quadros.len() - 1);
    let modelo = Model::from_gltf(&std::fs::read(&a[1]).expect("cena.glb")).expect("glb");
    let mut base = Scene::new();
    let inst = modelo.add_to(&mut base, None);
    let nomes: Vec<Option<NodeId>> = j["nos"].as_array().unwrap().iter().map(|n| inst.find(&base, n.as_str().unwrap())).collect();
    let faltam: Vec<&str> = j["nos"].as_array().unwrap().iter().zip(&nomes).filter(|(_, id)| id.is_none()).map(|(n, _)| n.as_str().unwrap()).collect();
    if !faltam.is_empty() { eprintln!("aviso: {} nós do json não estão no glb: {:?}", faltam.len(), &faltam[..faltam.len().min(8)]); }
    for (nome, ac) in j["nomes"].as_object().into_iter().flatten() {
        let Some(id) = inst.find(&base, nome) else { continue };
        let mut alvos = vec![id];
        alvos.extend(base.get(id).unwrap().children().iter().copied().filter(|c| base.get(*c).is_some_and(|n| n.name.is_none() && n.as_mesh().is_some())));
        for id in alvos {
            let Some(m) = base.get_mut(id).unwrap().mesh_mut() else { continue };
            m.material.clearcoat = f(&ac["verniz"]);
            m.material.clearcoat_roughness = 0.16;
            m.material.reflection = f(&ac["reflexo"]);
            if ac["sem_sombra"].as_bool() == Some(true) { m.cast_shadow = false; m.receive_shadow = false; m.material.fog = false; }
        }
    }
    let repouso: Vec<Option<(NodeId, Pose)>> = nomes.iter().map(|id| id.map(|id| { let n = base.get(id).unwrap(); (id, (n.position, n.rotation, n.scale)) })).collect();
    let passo = a.get(6).and_then(|x| x.parse().ok()).unwrap_or(1usize).max(1);
    std::fs::create_dir_all(&a[3]).unwrap();
    let t0 = std::time::Instant::now();
    // monta a cena no quadro i, andando `d` (fração de quadro) na direção do vizinho do mesmo plano, para o borrão de movimento
    let monta = |i: usize, d: f32| -> (Scene, Camera) {
        let q = &quadros[i];
        let k = if d < 0.0 { if i > 0 && q["corte"].as_bool() != Some(true) { i - 1 } else { i } } else if i + 1 < quadros.len() && quadros[i + 1]["corte"].as_bool() != Some(true) { i + 1 } else { i };
        let u = if k == i { 0.0 } else { d.abs() };
        let mut p = poses(q, &repouso);
        if u > 0.0 {
            for (x, y) in p.iter_mut().zip(poses(&quadros[k], &repouso)) {
                if x.2.length_squared() < 1e-8 || y.2.length_squared() < 1e-8 { continue; }
                *x = (x.0.lerp(y.0, u), x.1.slerp(y.1, u), x.2.lerp(y.2, u));
            }
        }
        let mut s = base.clone();
        for (r, (po, ro, sc)) in repouso.iter().zip(p) {
            let Some((id, _)) = r else { continue };
            let n = s.get_mut(*id).unwrap();
            n.position = po; n.rotation = ro; n.scale = sc; n.visible = sc.length_squared() > 1e-8;
        }
        let ceu = cor(&q["ceu"]);
        let mut s = s.background(Background::Color(ceu)).environment(Environment::Studio(Studio { sky: ceu, horizon: cor(&q["horizonte"]), ground: cor(&q["chao"]), intensity: f(&q["amb"]), rotation: 0.0,
            softboxes: q["caixas"].as_array().map(|v| v.iter().map(|b| SoftBox::new(v3(&b["dir"]), f(&b["l"]), f(&b["a"]), cor(&b["cor"]))).collect()).unwrap_or_default() }));
        if q["nevoa"].is_object() { let n = &q["nevoa"]; s = s.fog(Fog::Linear { color: cor(&n["cor"]), near: f(&n["perto"]), far: f(&n["longe"]) }); }
        if q["espelho"].as_bool() == Some(true) { s = s.reflector(Reflector::floor().scale(0.5)); }
        for l in q["luzes"].as_array().unwrap() {
            let (p, d, k, i_) = (v3(&l["pos"]), v3(&l["dir"]), cor(&l["cor"]), f(&l["w"]));
            if i_ <= 0.0 { continue; }
            let luz = match l["tipo"].as_str().unwrap() {
                "sol" => {
                    let b = &l["caixa"];
                    let sol = Light::directional(k, i_, -d);
                    if b.is_array() { sol.with_shadow(Shadow { bounds: Some(Aabb::from_points([v3(&b[0]), v3(&b[1])])), softness: f(&l["suave"]).max(0.5), strength: ou(&l["forca"], 1.0), map_size: ou(&l["mapa"], 2048.0) as u32, ..Default::default() }) } else { sol }
                }
                "foco" => Light::spot(k, i_, f(&l["ang"]), f(&l["mistura"]).max(0.05)).pointing(d),
                _ => Light::point(k, i_, 0.0),
            };
            s.add(Node::light(luz).with_position(p));
        }
        let le = |c: &Value| (v3(&c["pos"]), v3(&c["alvo"]), f(&c["fov"]), f(&c["giro"]), v3(&c["foco"]), f(&c["desfoque"]));
        let (x, y) = (le(&q["cam"]), le(&quadros[k]["cam"]));
        let (p, alvo, fov, giro, foco) = (x.0.lerp(y.0, u), x.1.lerp(y.1, u), x.2 + (y.2 - x.2) * u, x.3 + (y.3 - x.3) * u, x.4.lerp(y.4, u));
        (s, Camera::perspective(fov).position(p).look_at(alvo).roll(giro).focus(p.distance(foco), x.5))
    };
    // Vários quadros ao mesmo tempo: dentro de um quadro há etapas de um núcleo só (posar a cena, PNG) que deixavam os outros núcleos parados.
    // A imagem não muda (cada quadro depende só do próprio json). FFMAQUETE_JUNTOS=1 volta ao modo de um por vez.
    let juntos = std::env::var("FFMAQUETE_JUNTOS").ok().and_then(|x| x.parse().ok()).unwrap_or_else(rayon::current_num_threads).max(1);
    let feitos = std::sync::atomic::AtomicUsize::new(0);
    let fila: Vec<usize> = (de..=ate).step_by(passo).filter(|i| !std::path::Path::new(&format!("{}/{:05}.png", a[3], i)).exists()).collect();
    let desenha = |i: usize| {
        let arq = format!("{}/{:05}.png", a[3], i);
        let q = &quadros[i];
        let pos = if q["pos"].is_object() { &q["pos"] } else { &j["pos"] };
        let r = Renderer::new(w, h).cpu().bloom(Bloom { strength: f(&pos["brilho"]), radius: 0.5, threshold: ou(&pos["limiar"], 1.15) }).exposure(f(&pos["exposicao"]))
            .tone_mapping(if pos["tom"].as_str() == Some("neutro") { ToneMapping::Neutral } else { ToneMapping::Aces });
        let amostras = q["borrao"].as_u64().unwrap_or(1) as usize;
        let px = if amostras > 1 { r.render_motion_blur_pixels(amostras, |o| monta(i, o * 0.55)) } else { let (s, c) = monta(i, 0.0); r.render_pixels(&s, &c) };
        // grava com outro nome e renomeia: rodada cortada no meio não deixa PNG pela metade, que a retomada pularia
        let parte = format!("{arq}.parte");
        image::save_buffer_with_format(&parte, &px.to_straight_rgba(), w, h, image::ExtendedColorType::Rgba8, image::ImageFormat::Png).unwrap();
        std::fs::rename(&parte, &arq).unwrap();
        let n = feitos.fetch_add(1, std::sync::atomic::Ordering::Relaxed) + 1;
        if n % 30 == 0 { println!("quadro {i} ({:.2} s por quadro)", t0.elapsed().as_secs_f32() / n as f32); }
    };
    // `juntos` trabalhadores puxam da fila; o resto do pool ajuda dentro de cada quadro
    let prox = std::sync::atomic::AtomicUsize::new(0);
    std::thread::scope(|e| {
        for _ in 0..juntos.min(fila.len().max(1)) {
            e.spawn(|| while let Some(&i) = fila.get(prox.fetch_add(1, std::sync::atomic::Ordering::Relaxed)) { desenha(i) });
        }
    });
    let feitos = feitos.into_inner();
    println!("FIM {feitos} quadros em {:.1} s", t0.elapsed().as_secs_f32());
}
