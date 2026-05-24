print("hello")

#f'{client.user} Message sent privately! :thumbsup:'

#client.guilds[0] sends Thisguy248's Hub

"""
@client.event
async def on_ready():
  print('We have logged in as {0.user}'.format(client))

  for guild in client.guilds:
    if guild.name == os.getenv('GUILD'):
      break

  print(
    f'{client.user} is connected to the following guild:\n'
    f'{guild.name}(id: {guild.id})'
  )
"""

"""
@client.event
async def on_member_join(member):
    await member.create_dm()
    await member.dm_channel.send(
        f'Hi {member.name}, welcome to my Discord server!'
    )
"""

#if message.content.startswith("/rand"):
#    await message.channel.send(random.randint(0,9999))