import discord
import os
import requests
import json
import random
from replit import db
from keep_alive import keep_alive

client = discord.Client()

sad_words = ["sad", "depressed", "unhappy", "angry", "miserable", "depressing", "test"]

starter_en = [
  "Starting up!",
  "Hang in there.",
  "Interesting"
]

if "responding" not in db.keys():
  db["responding"] = True

def get_quote():
  response = requests.get("https://zenquotes.io/api/random")
  json_data = json.loads(response.text)
  quote = json_data[0]['q'] + " -" + json_data[0]['a']
  return(quote)

def update_en(en_msg):
  if "en" in db.keys():
    en = db["en"]
    en.append(en_msg)
    db["en"] = en
  else:
    db["en"] = [en_msg]

def delete_en(index):
  en = db["en"]
  if len(en) > index:
    del en[index]
    db["en"] = en

@client.event
async def on_ready():
  print('We have logged in as {0.user}'.format(client))

  guild = discord.utils.get(client.guilds, name=os.getenv('GUILD'))
  print(
    f'{client.user} is connected to the following guild:\n'
    f'{guild.name}(id: {guild.id})'
  )

  members = '\n - '.join([member.name for member in guild.members])
  print(f'Guild Members:\n - {members}')

@client.event
async def on_message(message):
  if message.author == client.user:
    return

  msg = message.content

  if message.content.startswith('$hello'):
    await message.channel.send('Hello!')

  if message.content.startswith('$ins'):
    quote = get_quote()
    await message.channel.send(quote)

  if db["responding"]:
    options = starter_en
    if "en" in db.keys():
      options = options + db["en"]

    if any(word in msg for word in sad_words):
      await message.channel.send(random.choice(starter_en))

  if msg.startswith("$new"):
    en_msg = msg.split("$new ",1)[1]
    update_en(en_msg)
    await message.channel.send("New EN MSG added.")

  if msg.startswith("$del"):
    en = []
    if "en" in db.keys():
      index = int(msg.split("$del",1)[1])
      delete_en(index)
      en = db["en"]
    await message.channel.send(en)

  if msg.startswith("$list"):
    en = []
    if "en" in db.keys():
      en = db["en"]
      await message.channel.send(en)

  if msg.startswith("$responding"):
    value = msg.split("$responding ",1)[1]

    if value.lower() == "true":
      db["responding"] = True
      await message.channel.send("Responding is on.")
    else:
      db["responding"] = False
      await message.channel.send("Responding is off.")

  if msg.startswith("/price"):
    await message.channel.send("```\nBazooka                 300-400k\nHealing Staff           750k\nRadiation Rifle         450k\nThe Detonator           450-500k\nHeavy Machine Gun       350-400k\nMediGun                 100-150k\nPotato Launcher         400-450k\nRailGun                 500-550k\nJetPack                 500-550k\nNeedler                 300-350k\nEnder Staff             400k\nRay Gun                 550k\nPepper Spray            200-250k\nMini-Gun                200-250k\nFlameThrower            250-300k\nChainsaw                250k\nJumper                  80-100k\nLithium's Disintegrater 3m\nNixys Relativity Rifle  5m```")

  if msg.startswith("/add"):
    item_data = msg.split(None,1)[1].split()
    gta_data = []
    if "gta_price" in db.keys():
      gta_data = db["gta_price"]
      gta_data.append(item_data)
      db["gta_price"] = gta_data
    else:
      db["gta_price"] = [item_data]
    await message.channel.send(db["gta_price"][len(db["gta_price"]) - 1][0] + " successfully added.")

  if msg.startswith("/view"):
    prices = []
    if "gta_price" in db.keys():
      prices = db["gta_price"]
    await message.channel.send(prices)

  if msg.startswith("/t"):
    embed = discord.Embed(
    color = discord.Color.orange()
    )
    embed.set_author(name="Test:")
    embed.add_field(name="/Test " + str(message.author), value="Test cmd", inline=False)
    await message.channel.send(embed=embed)
    await message.channel.send("Message sent privately! :thumbsup:")

  if msg.startswith("/atme"):
    await message.channel.send("<@" + str(message.author.id) + ">")

      
keep_alive()
client.run(os.getenv('TOKEN'))