# News posts (X + Bluesky). X text is the source; Bluesky swaps handles for plain names.
X = {
"N1 superrare sales": """💎 sold two 1/1s on @SuperRare while i was away: system agents to @justinaversano and overstimulation to @sjf_keef

that makes four months in a row of 1/1 sales there, after almost three years without a single sale on the platform. thank you both 💟""",
"N2 modda board": """🏛️ i've accepted a seat on the advisory council of @moddadotorg, as founder and curator of ÌTÀN: west african artistry.

@h0piummm has championed Black artists for years, and it's an honor to contribute. thank you for trusting me + for everything you're building 💟""",
"N3 marfa art blocks": """🌎 my work was included in two separate curations at @artblocks_io marfa: \"e dey sweet\" (2023) in @moddadotorg's opening exhibition, proof of culture, and \"system agents\" (2026) in a separate show curated by @aventurine_eth""",
"N4 tokyo": """🇯🇵 got photos back of my work exhibited at the second AI psychosis summit (@aipsummit) in tokyo, including a billboard in shibuya 🥹""",
"N5 philly": """📸 got an incredible photo of my piece \"algorithmic bloom\" (2026) back from the root 2 fruit festival in philly, curated by @4bidden4ruit4

thank you @tyspectives and @organicstonez for another incredible opportunity 💟""",
"N6 webbie social": """🌀 my art was featured in @webbiesocialapp's beyond the algorithm exhibition on @objktcom, and in a special edition of @WeArePixlyne magazine

all 3 editions of "pruning for the algo" (left) were collected. thank you @artmonochrome2, @chazwesley99 and the webbie team!

"harvesting likes" (right), the 1/1 from the same show, is still available ↓""",
"N7 nygilia": """💬 recently met up with fellow artist @nygi_xxv after her starlight drop to catch up and chat about art before she went off to @artblocks_io marfa

really grateful this crazy nft world connected us. getting to know nygi this year felt like reconnecting with a long lost family member""",
"N9 open calls": """📨 applied to a bunch of open calls through @thehugart and @webbiesocialapp while i was offline 🤞🏽""",
"N12 keef sale (beast)": """💎 "the beast wears my face" (2026) is now in the collection of @sjf_keef on @SuperRare

so grateful for keef's continued patronage of my work across blockchains and marketplaces this year 💟""",
"N13 justin exhibition": """went to the opening day of @justinaversano's "moments of the unknown" in nyc 🥹

a year spent documenting humanity across all seven continents, spread across several floors of an entire building. i was lucky to be part of a small group he walked through floor by floor, sharing the theme and what inspired it.

my favorite touches: QR codes that played music alongside the work, and one that turned your selfie into the style of the exhibition 📸 (mine's the first photo)

it meant so much to meet justin and @ViktoriaNagibi1 in person and thank them for adding my work to the @fndzionaversano collection 💟""",
"N14 sales stats": """i had claude go through my whole sales history since march 2023, and the numbers made me emotional 🥹

474 artworks sold to 273 collectors. over $12,000 in art across ethereum and tezos

i'm so grateful for this technology, for my community, and for everyone who loves my art enough to pay for it with magic internet money. thank you 💟""",
"N11 wrap-up": """so yeah, while i was away, i was taking care of my health, finding a home, making moves with my art, building new creative tools, and being reminded of the kindness of strangers 🥹""",
}
BSKY = {"@SuperRare":"superrare","@justinaversano":"justin aversano","@sjf_keef":"keef","@moddadotorg's":"MoDDA's",
        "@moddadotorg":"MoDDA","@h0piummm":"sian","@aventurine_eth":"aventurine","@webbiesocialapp's":"webbie social's",
        "@webbiesocialapp":"webbie social","@WeArePixlyne":"pixlyne","@objktcom":"objkt","@nygi_xxv":"nygilia","@thehugart":"the hug"," (@aipsummit)":"","@4bidden4ruit4":"forbidden fruit","@tyspectives":"tyspectives","@organicstonez":"organicstonez","@artblocks_io marfa":"art blocks marfa","@justinaversano's":"justin aversano's","@ViktoriaNagibi1":"viktoria","@fndzionaversano":"fondazione aversano","@artblocks_io":"art blocks","@artmonochrome2":"artmonochrome2","@chazwesley99":"chazwesley99"}
def bsky(t):
    for k in sorted(BSKY,key=len,reverse=True): t=t.replace(k,BSKY[k])
    return t
if __name__=="__main__":
    for k,v in X.items():
        b=bsky(v); assert '@' not in b, k
        print(f"{k}: x {len(v)} · bluesky {len(b)}")
