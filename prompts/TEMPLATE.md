# H3 prompt template (Singularity V2, 1080p)

MiniMax H3 reads a structured prompt. Keep these section names in this order, one prompt per 5 s shot.
Keep the whole prompt well under ~5,000 characters, the length the Singularity V2 model card recommends.
In the text, write `<Picture N>` for the Nth `--ref` image and `<Subject N>` for each person or place.

```text
subject_definitions:
<Subject 1> is the person in <Picture 1> and <Picture 2>: <age, build, face shape, skin tone, hair, eye colour, every accessory such as glasses or earrings, clothing, shoes>.
<Subject 2> is the location in <Picture 3>: <the details that must stay the same, such as signs, colours and architecture>.
summary:
[reference generation] <One sentence: who does what, where, and the camera move, in one five-second shot.>
retention_analysis:
<Subject 1> (appears in [Shot 1]): fully_preserved - <face, accessories, clothing stay exactly as in <Picture 1> and <Picture 2>>.
<Subject 2> (appears in [Shot 1]): fully_preserved - <what must not change>.
detailed_description:
The target video is a five-second photorealistic vertical shot at <time of day>, natural lighting, realistic textures, <lens>, <colour grade>. <Subject 1> always wears <her/his/their> <key accessory> in every frame. <Her/His/Their> skin behind <the key accessory> is real human skin: visible pores, fine natural texture, subtle imperfections and soft natural sheen, matte, never smooth, waxy, plastic or glossy. [Shot 1] <What happens, second by second, and how the camera moves.> Only one person in the shot, with two arms, two legs and one head. <Her/His/Their> face stays exactly the face from <Picture 1> in every frame: <face shape>, <key accessory> always on, <hair>, <expression>.
overall_soundscape: <ambience, footsteps, objects, whooshes>
non_diegetic_music: None.
```

## The rules that made the difference

1. **Style words first.** `photorealistic, natural lighting, realistic textures` in the first sentence of
   `detailed_description`. The Singularity V2 card lists these keywords for its photorealistic style.
2. **Real-skin sentence.** The block above made skin look like skin instead of a smooth beauty filter.
3. **Name every key accessory inside the skin sentence.** With the skin sentence alone, the model dropped the
   subject's glasses: it weighted the new text above the reference images. Writing "skin behind her thin wire
   glasses" and "always wears her thin wire glasses in every frame" kept them in every frame.
4. **Say how many people there are.** "Only one person in the shot, with two arms, two legs and one head"
   prevents a duplicated person, which shows up more often at higher Sol sparsity.
5. **Restate the face at the end.** The last sentence ties the face back to `<Picture 1>`.

## Example (invented subject)

```text
subject_definitions:
<Subject 1> is the man in <Picture 1>: a man in his sixties with a lean build, a long oval face, warm olive skin, short grey hair, a short grey beard, round tortoiseshell glasses, a navy cardigan over a white shirt and brown leather shoes.
<Subject 2> is the location in <Picture 2>: a small corner bakery with a green wooden facade, gold lettering that reads FORNO, a striped awning and a bicycle leaning on the window.
summary:
[reference generation] <Subject 1> steps out of <Subject 2> holding a paper bag of bread, smiles at the camera and walks past it as the camera pans with him, in one five-second shot.
retention_analysis:
<Subject 1> (appears in [Shot 1]): fully_preserved - his face, round glasses, beard, cardigan and shoes stay exactly as in <Picture 1>.
<Subject 2> (appears in [Shot 1]): fully_preserved - the green facade, FORNO lettering, awning and bicycle stay exactly as in <Picture 2>.
detailed_description:
The target video is a five-second photorealistic vertical shot on a quiet morning, natural lighting, realistic textures, 35 mm lens, soft film colour grade. <Subject 1> always wears his round tortoiseshell glasses in every frame. His skin behind his round tortoiseshell glasses is real human skin: visible pores, fine wrinkles, natural texture, subtle imperfections and soft natural sheen, matte, never smooth, waxy, plastic or glossy. [Shot 1] The camera waits on the pavement as <Subject 1> pushes the bakery door open and steps out with a paper bag of bread against his chest. He notices the camera, gives a small warm smile and walks past it; the camera pans to follow him, keeping the FORNO sign in the background. Only one person in the shot, with two arms, two legs and one head. His face stays exactly the face from <Picture 1> in every frame: long oval face, round glasses always on, short grey beard, warm smile.
overall_soundscape: A door bell chimes, paper bag rustles, footsteps on stone, distant street ambience.
non_diegetic_music: None.
```
