import json
g = {f["id"]: f for f in json.load(open("guion/guion.json"))["frases"]}
F = ["c01f03","c08f07","c01f05","c01f01","c03f02","c09f10","c09f08","c08f04","c07f05","c09f03"]
EMO = dict(calma="Calm, warm and unhurried delivery, with soft natural breaths and gentle falling cadences.",
 curiosidad="Intrigued, inviting delivery, as if sharing a secret; lively rising melody and a hint of a smile.",
 asombro="Quiet awe and wonder; breathy, expansive melody, with a slow, amazed emphasis.",
 duda="Reflective doubt; questioning, slightly hesitant, slower and softer, with a thoughtful pause.",
 énfasis="Firm conviction; more energy and projection, clearly stressing the key words.")
AC = " Native Latin American Spanish speaker with a neutral pan-American accent (Mexico City / Bogotá dubbing standard), with seseo; never a Spain accent. Studio-quality, clean close microphone recording. "
N = dict(
 n01="Male narrator, 45 years old, deep warm baritone, documentary storyteller, intimate and expressive.",
 n02="Male narrator, 38 years old, medium-low velvety voice, curious science communicator, natural conversational intonation.",
 n03="Male narrator, 60 years old, wise gravelly low voice, patient philosopher telling a story by the fire.",
 n04="Male narrator, 32 years old, bright clear tenor, enthusiastic and agile, audiobook actor.",
 n05="Male narrator, 50 years old, resonant bass-baritone, elegant cinematic trailer calm, very expressive dynamics.",
 n06="Male narrator, 42 years old, soft-spoken, close and tender voice, contemplative, melodic phrasing.",
 n07="Female narrator, 40 years old, warm mezzo-soprano, documentary storyteller, expressive and natural.",
 n08="Female narrator, 30 years old, clear bright voice, curious science communicator, lively intonation.",
 n09="Female narrator, 55 years old, deep contralto, serene and wise, theatrical nuance.",
 n10="Female narrator, 36 years old, velvety intimate voice, contemplative audiobook actress, melodic phrasing.")
T = [dict(motor="design", id=f"{n}_{f}", texto=g[f]["habla"], instruct=d + AC + EMO[g[f]["emocion"]], tomas=[11, 12]) for n, d in N.items() for f in F]
T += [dict(motor="custom", id=f"{n}_{f}", texto=g[f]["habla"], speaker=s, instruct="Neutral Latin American Spanish accent, never a Spain accent. Documentary narrator. " + EMO[g[f]["emocion"]], tomas=[11, 12]) for n, s in (("n11", "Ryan"), ("n12", "Aiden")) for f in F]
json.dump(T, open("voz/tareas_audicion.json", "w"), ensure_ascii=False, indent=1); print(len(T))
