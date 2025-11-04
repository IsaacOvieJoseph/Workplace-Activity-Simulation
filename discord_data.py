import discord
from discord.ext import commands
import asyncio
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
import json


# ============================================================================
# CONFIGURATION - Edit these values
# ============================================================================
load_dotenv()
# Discord Bot Configuration
BOT_TOKEN = os.getenv("BOT")   # Your bot token from Discord Developer Portal
GUILD_ID = int(os.getenv("GUILD"))     # Your Discord server ID (right-click server > Copy Server ID)

# Time Range Configuration
# Format: 'YYYY-MM-DD' for dates, 'HH:MM' for times (24-hour format)
START_DATE = '2025-11-05'  # When to start posting messages
START_TIME = '08:00'        # First message time
END_DATE = '2025-11-08'     # When to stop posting messages
END_TIME = '18:00'          # Last message time

# Examples:
# - Post tomorrow 9AM-5PM: START_DATE='2025-11-05', START_TIME='09:00', END_DATE='2025-11-05', END_TIME='17:00'
# - Spread over a week: START_DATE='2025-11-04', END_DATE='2025-11-11'
# - Weekend schedule: START_DATE='2025-11-09', START_TIME='10:00', END_DATE='2025-11-10', END_TIME='16:00'

# ============================================================================

# Team Members Data
team_members = [
    {'name': 'Sarah Chen', 'role': 'Project Lead', 'color': 0x3498db},
    {'name': 'Marcus Johnson', 'role': 'Backend Dev', 'color': 0xe74c3c},
    {'name': 'Priya Patel', 'role': 'Frontend Dev', 'color': 0x2ecc71},
    {'name': 'Alex Kim', 'role': 'DevOps Engineer', 'color': 0xf39c12},
    {'name': 'Jordan Lee', 'role': 'Designer', 'color': 0x9b59b6}
]

# Message templates with relative timing
# 'day': 0-4 (represents 5 working days, will be scaled to your date range)
# 'hour': 0-24 (hour of the day, will be scaled to your work hours)
message_templates = [
    # Day 0 - Morning
    {'channel': 'general', 'author': 'Sarah Chen', 'day': 0, 'hour': 8.5, 'content': 'Good morning team! ☀️ New week, new sprint. Let\'s make it count!'},
    {'channel': 'general', 'author': 'Marcus Johnson', 'day': 0, 'hour': 8.6, 'content': 'Morning! Ready to tackle the new features this week.'},
    {'channel': 'general', 'author': 'Priya Patel', 'day': 0, 'hour': 8.7, 'content': 'Good morning everyone! Excited about the dashboard redesign 🎨'},
    {'channel': 'general', 'author': 'Jordan Lee', 'day': 0, 'hour': 8.8, 'content': 'Morning team! I\'ve got the new wireframes ready to share'},
    {'channel': 'general', 'author': 'Alex Kim', 'day': 0, 'hour': 9.0, 'content': 'Good morning! Infrastructure upgrades went smoothly over the weekend 💪'},
    
    # Day 0 - Mid-morning
    {'channel': 'development', 'author': 'Sarah Chen', 'day': 0, 'hour': 10.25, 'content': 'Sprint planning in 15 mins. Join the call when ready!'},
    {'channel': 'development', 'author': 'Marcus Johnson', 'day': 0, 'hour': 10.75, 'content': 'I\'ll take the API optimization tasks. Should improve response times by 40%'},
    {'channel': 'development', 'author': 'Priya Patel', 'day': 0, 'hour': 10.8, 'content': 'I\'ll work on the new component library. Want to make it reusable across all pages'},
    {'channel': 'general', 'author': 'Jordan Lee', 'day': 0, 'hour': 11.0, 'content': 'Posted the wireframes in Figma. Link in #design-assets'},
    
    # Day 0 - Afternoon
    {'channel': 'development', 'author': 'Alex Kim', 'day': 0, 'hour': 14.3, 'content': 'Setting up the new monitoring stack. We\'ll have much better observability soon 📊'},
    {'channel': 'random', 'author': 'Priya Patel', 'day': 0, 'hour': 15.5, 'content': 'Coffee break! ☕ Anyone joining?'},
    {'channel': 'random', 'author': 'Jordan Lee', 'day': 0, 'hour': 15.5, 'content': 'Be right there!'},
    {'channel': 'development', 'author': 'Marcus Johnson', 'day': 0, 'hour': 16.75, 'content': 'First optimization PR is up. Reduced query time from 800ms to 320ms 🚀'},
    {'channel': 'general', 'author': 'Sarah Chen', 'day': 0, 'hour': 17.0, 'content': 'Great start to the sprint everyone! See you tomorrow 👋'},
    
    # Day 1 - Morning
    {'channel': 'general', 'author': 'Marcus Johnson', 'day': 1, 'hour': 8.75, 'content': 'Morning! Deployed the optimizations to staging last night. All tests passing ✅'},
    {'channel': 'general', 'author': 'Sarah Chen', 'day': 1, 'hour': 9.0, 'content': 'Good morning! Daily standup in 15 mins'},
    {'channel': 'general', 'author': 'Priya Patel', 'day': 1, 'hour': 9.1, 'content': 'Morning team! Component library is coming along nicely'},
    {'channel': 'general', 'author': 'Alex Kim', 'day': 1, 'hour': 9.2, 'content': 'Good morning! Monitoring stack is live. Check out the new dashboards!'},
    
    # Day 1 - Late morning
    {'channel': 'development', 'author': 'Jordan Lee', 'day': 1, 'hour': 10.5, 'content': 'Working on the mobile-responsive designs today. Tablets are tricky!'},
    {'channel': 'development', 'author': 'Priya Patel', 'day': 1, 'hour': 10.75, 'content': 'Let me know if you need help testing on different screen sizes'},
    {'channel': 'development', 'author': 'Marcus Johnson', 'day': 1, 'hour': 11.3, 'content': 'Starting on the caching layer. Redis cluster is ready to go'},
    {'channel': 'general', 'author': 'Sarah Chen', 'day': 1, 'hour': 12.0, 'content': 'Great progress this morning! Keep it up team 💪'},
    
    # Day 1 - Afternoon
    {'channel': 'development', 'author': 'Alex Kim', 'day': 1, 'hour': 14.0, 'content': 'Found a potential security issue in the auth flow. Creating a ticket now'},
    {'channel': 'development', 'author': 'Sarah Chen', 'day': 1, 'hour': 14.1, 'content': 'Thanks for catching that Alex. Let\'s prioritize it. What\'s the severity?'},
    {'channel': 'development', 'author': 'Alex Kim', 'day': 1, 'hour': 14.2, 'content': 'Medium severity. Not exploitable in production but should fix before next release'},
    {'channel': 'development', 'author': 'Marcus Johnson', 'day': 1, 'hour': 14.25, 'content': 'I can take a look after I finish the caching work. Should be done in an hour'},
    {'channel': 'random', 'author': 'Jordan Lee', 'day': 1, 'hour': 15.75, 'content': 'Who\'s watching the game tonight? 🏀'},
    {'channel': 'random', 'author': 'Priya Patel', 'day': 1, 'hour': 15.8, 'content': 'Me! Should be a good one'},
    {'channel': 'general', 'author': 'Alex Kim', 'day': 1, 'hour': 17.5, 'content': 'Security fix is merged. All good! 🔒'},
    
    # Day 2 - Morning
    {'channel': 'general', 'author': 'Sarah Chen', 'day': 2, 'hour': 8.5, 'content': 'Good morning team! We\'re halfway through the sprint 🎯'},
    {'channel': 'general', 'author': 'Priya Patel', 'day': 2, 'hour': 8.7, 'content': 'Morning! Component library is ready for review. Excited to show you all!'},
    {'channel': 'general', 'author': 'Marcus Johnson', 'day': 2, 'hour': 8.8, 'content': 'Good morning! Caching layer is complete. Testing shows 60% faster page loads 🚀'},
    {'channel': 'general', 'author': 'Jordan Lee', 'day': 2, 'hour': 9.0, 'content': 'Morning everyone! Mobile designs are done and looking sharp 📱'},
    {'channel': 'general', 'author': 'Alex Kim', 'day': 2, 'hour': 9.2, 'content': 'Good morning! Server metrics looking great with the new optimizations'},
    
    # Day 2 - Mid-morning
    {'channel': 'development', 'author': 'Sarah Chen', 'day': 2, 'hour': 10.5, 'content': 'Let\'s do a quick demo of everyone\'s work at 11 AM. Stakeholders want to see progress'},
    {'channel': 'development', 'author': 'Priya Patel', 'day': 2, 'hour': 10.6, 'content': 'Perfect! I\'ll prepare the component library walkthrough'},
    {'channel': 'development', 'author': 'Marcus Johnson', 'day': 2, 'hour': 10.7, 'content': 'I\'ll show the performance improvements with some before/after charts'},
    {'channel': 'general', 'author': 'Sarah Chen', 'day': 2, 'hour': 12.25, 'content': 'Excellent demo team! Stakeholders are really impressed 🎉'},
    
    # Day 2 - Afternoon
    {'channel': 'development', 'author': 'Jordan Lee', 'day': 2, 'hour': 14.0, 'content': 'Starting implementation of the mobile responsive styles with Priya\'s components'},
    {'channel': 'development', 'author': 'Priya Patel', 'day': 2, 'hour': 14.2, 'content': 'Awesome! Let me know if you need any component adjustments'},
    {'channel': 'development', 'author': 'Alex Kim', 'day': 2, 'hour': 15.5, 'content': 'Running load tests on the new caching setup. Results look promising so far'},
    {'channel': 'random', 'author': 'Marcus Johnson', 'day': 2, 'hour': 16.0, 'content': 'Anyone interested in team dinner tomorrow? There\'s a new restaurant nearby 🍽️'},
    {'channel': 'random', 'author': 'Sarah Chen', 'day': 2, 'hour': 16.1, 'content': 'Count me in! What time?'},
    {'channel': 'random', 'author': 'Jordan Lee', 'day': 2, 'hour': 16.2, 'content': 'I\'m in! 7 PM work for everyone?'},
    {'channel': 'random', 'author': 'Priya Patel', 'day': 2, 'hour': 16.2, 'content': 'Perfect! See you all there 😊'},
    
    # Day 3 - Morning
    {'channel': 'general', 'author': 'Alex Kim', 'day': 3, 'hour': 8.6, 'content': 'Good morning! Load tests completed overnight. System handles 5000 concurrent users! 💪'},
    {'channel': 'general', 'author': 'Sarah Chen', 'day': 3, 'hour': 8.75, 'content': 'That\'s incredible Alex! Way above our target. Morning everyone!'},
    {'channel': 'general', 'author': 'Priya Patel', 'day': 3, 'hour': 8.9, 'content': 'Morning team! That\'s amazing news. Our users are going to love the speed'},
    {'channel': 'general', 'author': 'Marcus Johnson', 'day': 3, 'hour': 9.0, 'content': 'Good morning! Working on the final API endpoints today'},
    {'channel': 'general', 'author': 'Jordan Lee', 'day': 3, 'hour': 9.2, 'content': 'Morning! Mobile UI is about 75% complete. Should finish today'},
    
    # Day 3 - Late morning
    {'channel': 'development', 'author': 'Priya Patel', 'day': 3, 'hour': 10.75, 'content': 'Integrated all of Jordan\'s mobile designs. Testing across different devices now 📱'},
    {'channel': 'development', 'author': 'Jordan Lee', 'day': 3, 'hour': 11.0, 'content': 'It looks perfect on my tablet! Great work Priya'},
    {'channel': 'development', 'author': 'Marcus Johnson', 'day': 3, 'hour': 11.5, 'content': 'All API endpoints are complete and documented. PR is ready for review'},
    {'channel': 'general', 'author': 'Sarah Chen', 'day': 3, 'hour': 12.0, 'content': 'Amazing progress! We\'re ahead of schedule 🚀'},
    
    # Day 3 - Afternoon
    {'channel': 'development', 'author': 'Alex Kim', 'day': 3, 'hour': 14.25, 'content': 'Setting up automated deployment pipeline. Should be ready by tomorrow'},
    {'channel': 'development', 'author': 'Sarah Chen', 'day': 3, 'hour': 14.3, 'content': 'Perfect timing! We can use it for tomorrow\'s release'},
    {'channel': 'development', 'author': 'Priya Patel', 'day': 3, 'hour': 15.75, 'content': 'Mobile responsive design is complete! Works beautifully on all screen sizes ✨'},
    {'channel': 'general', 'author': 'Marcus Johnson', 'day': 3, 'hour': 16.5, 'content': 'All code reviews done for today. Everything looks solid!'},
    {'channel': 'random', 'author': 'Jordan Lee', 'day': 3, 'hour': 18.75, 'content': 'That dinner was amazing! Thanks for organizing Marcus 🙏'},
    {'channel': 'random', 'author': 'Priya Patel', 'day': 3, 'hour': 18.8, 'content': 'Best team dinner ever! 🎉'},
    
    # Day 4 - Morning (Final Day)
    {'channel': 'general', 'author': 'Sarah Chen', 'day': 4, 'hour': 8.5, 'content': 'Good morning team! Final day of the sprint. Let\'s wrap up strong! 💪'},
    {'channel': 'general', 'author': 'Alex Kim', 'day': 4, 'hour': 8.7, 'content': 'Morning! Automated deployment pipeline is ready. Testing it now 🚀'},
    {'channel': 'general', 'author': 'Marcus Johnson', 'day': 4, 'hour': 8.8, 'content': 'Good morning! Running final integration tests'},
    {'channel': 'general', 'author': 'Priya Patel', 'day': 4, 'hour': 9.0, 'content': 'Morning everyone! Doing final UI polish and bug fixes'},
    {'channel': 'general', 'author': 'Jordan Lee', 'day': 4, 'hour': 9.2, 'content': 'Good morning! Creating the sprint review presentation 📊'},
    
    # Day 4 - Late morning
    {'channel': 'development', 'author': 'Alex Kim', 'day': 4, 'hour': 10.5, 'content': 'Automated pipeline test successful! Deployment time reduced from 30 mins to 5 mins ⚡'},
    {'channel': 'development', 'author': 'Sarah Chen', 'day': 4, 'hour': 10.6, 'content': 'That\'s fantastic Alex! This will be a game changer'},
    {'channel': 'development', 'author': 'Marcus Johnson', 'day': 4, 'hour': 11.0, 'content': 'All integration tests passing! We\'re ready for production 🎯'},
    {'channel': 'general', 'author': 'Priya Patel', 'day': 4, 'hour': 11.5, 'content': 'Final UI review complete. Everything looks perfect! ✨'},
    {'channel': 'general', 'author': 'Jordan Lee', 'day': 4, 'hour': 11.75, 'content': 'Sprint review slides are ready! This is going to be a great demo'}
]

def generate_timestamps(templates, start_date, start_time, end_date, end_time):
    """
    Generate actual timestamps for messages based on user's date/time range.
    Uses 'day' and 'hour' from templates to calculate positions.
    """
    # Parse start and end datetime
    start_dt = datetime.strptime(f"{start_date} {start_time}", '%Y-%m-%d %H:%M')
    end_dt = datetime.strptime(f"{end_date} {end_time}", '%Y-%m-%d %H:%M')
    
    total_duration = (end_dt - start_dt).total_seconds()
    
    if total_duration <= 0:
        print("⚠️  ERROR: End time must be after start time!")
        print(f"   Start: {start_dt}")
        print(f"   End: {end_dt}")
        return []
    
    # Find max day in templates (to normalize)
    max_day = max(msg['day'] for msg in templates)
    max_hour = 24  # Assume 24-hour day
    min_hour = 0
    
    # Calculate work hours per day from user's time range
    start_hour = int(start_time.split(':')[0]) + int(start_time.split(':')[1]) / 60
    end_hour = int(end_time.split(':')[0]) + int(end_time.split(':')[1]) / 60
    work_hours_per_day = end_hour - start_hour
    
    messages_with_timestamps = []
    
    for msg in templates:
        # Calculate the position (0.0 to 1.0) in the overall schedule
        day_progress = msg['day'] / max(max_day, 1)  # Position within days
        
        # Normalize hour to 0-1 within working hours
        hour_in_day = (msg['hour'] - start_hour) / work_hours_per_day
        hour_in_day = max(0, min(1, hour_in_day))  # Clamp to 0-1
        
        # Calculate overall position
        if max_day > 0:
            # Multi-day schedule
            days_duration = (max_day + 1) * work_hours_per_day * 3600  # in seconds
            position_seconds = (msg['day'] * work_hours_per_day * 3600) + (hour_in_day * work_hours_per_day * 3600)
            # Scale to actual duration
            scaled_position = (position_seconds / days_duration) * total_duration
        else:
            # Single day schedule
            scaled_position = hour_in_day * total_duration
        
        # Calculate actual timestamp
        msg_time = start_dt + timedelta(seconds=scaled_position)
        
        # Create new message with timestamp
        new_msg = msg.copy()
        new_msg['timestamp'] = msg_time.strftime('%Y-%m-%d %H:%M')
        del new_msg['day']  # Remove template fields
        del new_msg['hour']

        messages_with_timestamps.append(new_msg)
    
    return messages_with_timestamps

# Generate messages with actual timestamps
messages = generate_timestamps(message_templates, START_DATE, START_TIME, END_DATE, END_TIME)

# Initialize bot with necessary intents
intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
bot = commands.Bot(command_prefix='!', intents=intents)

def get_member_color(author_name):
    """Get color for a team member"""
    for member in team_members:
        if member['name'] == author_name:
            return member['color']
    return 0x99aab5

def get_member_role(author_name):
    """Get role for a team member"""
    for member in team_members:
        if member['name'] == author_name:
            return member['role']
    return 'Team Member'

@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord!')
    print(f'Bot is in {len(bot.guilds)} guild(s)')
    
    # Get the guild
    guild = bot.get_guild(GUILD_ID)
    if not guild:
        print(f"Error: Could not find guild with ID {GUILD_ID}")
        return
    
    print(f"Connected to guild: {guild.name}")
    
    # Start scheduled posting
    await schedule_messages(guild)

async def schedule_messages(guild):
    """Schedule messages to be posted at their specified times"""
    
    if not messages:
        print("❌ No messages to schedule! Check your time range configuration.")
        return
    
    # Find or create channels
    discord_channels = {}
    channel_names = set(msg['channel'] for msg in messages)
    
    print(f"\nSetting up {len(channel_names)} channels...")
    
    for channel_name in channel_names:
        channel = discord.utils.get(guild.text_channels, name=channel_name)
        
        if not channel:
            print(f"Creating channel: #{channel_name}")
            try:
                channel = await guild.create_text_channel(channel_name)
            except discord.Forbidden:
                print(f"Error: Bot doesn't have permission to create channels")
                return
            except Exception as e:
                print(f"Error creating channel {channel_name}: {e}")
                continue
        else:
            print(f"Found existing channel: #{channel_name}")
        
        discord_channels[channel_name] = channel
    
    # Sort messages by timestamp
    sorted_messages = sorted(messages, key=lambda x: x['timestamp'])
    
    if not sorted_messages:
        print("❌ No messages to schedule!")
        return
    
    first_msg_time = datetime.strptime(sorted_messages[0]['timestamp'], '%Y-%m-%d %H:%M')
    last_msg_time = datetime.strptime(sorted_messages[-1]['timestamp'], '%Y-%m-%d %H:%M')
    
    print(f"\n📅 Successfully scheduled {len(sorted_messages)} messages")
    print(f"📍 Time Range: {START_DATE} {START_TIME} to {END_DATE} {END_TIME}")
    print(f"📊 First message: {sorted_messages[0]['timestamp']}")
    print(f"📊 Last message: {sorted_messages[-1]['timestamp']}")
    print(f"⏰ Current time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"⏳ Duration: {(last_msg_time - first_msg_time).total_seconds() / 3600:.1f} hours")
    print("\n🤖 Bot is now running and will post messages at scheduled times...")
    print("📊 Status updates will appear below:\n")
    
    # Track posted messages
    posted_count = 0
    
    for msg in sorted_messages:
        # Parse the scheduled time
        scheduled_time = datetime.strptime(msg['timestamp'], '%Y-%m-%d %H:%M')
        current_time = datetime.now()
        
        # Calculate wait time
        wait_seconds = (scheduled_time - current_time).total_seconds()
        
        if wait_seconds > 0:
            # Wait until scheduled time
            hours = int(wait_seconds // 3600) - 24
            minutes = int((wait_seconds % 3600) // 60)
            seconds = int(wait_seconds % 60)
            
            print(f"⏳ Waiting {hours}h {minutes}m {seconds}s until next message...")
            print(f"   Next: '{msg['content'][:50]}...' at {msg['timestamp']} in #{msg['channel']}")
            
            await asyncio.sleep(wait_seconds)
        else:
            # Message is in the past, skip
            print(f"⚠️  Message scheduled for past time: {msg['timestamp']} - Skipping")
            continue
        
        # Post the message
        channel = discord_channels.get(msg['channel'])
        if not channel:
            print(f"❌ Channel {msg['channel']} not found - skipping message")
            continue
        
        try:
            # Create embed for the message
            embed = discord.Embed(
                description=msg['content'],
                color=get_member_color(msg['author'])
            )
            
            embed.set_author(
                name=f"{msg['author']} - {get_member_role(msg['author'])}"
            )
            
            embed.timestamp = scheduled_time
            
            # Send the message
            await channel.send(embed=embed)
            posted_count += 1
            
            print(f"✅ [{datetime.now().strftime('%H:%M:%S')}] Posted message {posted_count}/{len(sorted_messages)} - {msg['author']} in #{msg['channel']}")
            
        except discord.Forbidden:
            print(f"❌ Bot doesn't have permission to send messages in #{channel.name}")
            break
        except Exception as e:
            print(f"❌ Error posting message: {e}")
            continue
    
    print(f"\n🎉 All messages posted! Total: {posted_count}/{len(sorted_messages)}")
    print("✨ Bot will continue running. Press Ctrl+C to stop.")

# Run the bot
if __name__ == "__main__":
    print("""
╔════════════════════════════════════════════════════════════╗
║     Discord Scheduled Message Poster - Configurable      ║
╚════════════════════════════════════════════════════════════╝

📅 YOUR CONFIGURATION:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Start: {START_DATE} at {START_TIME}
  End:   {END_DATE} at {END_TIME}
  
🤖 QUICK START GUIDE:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1️⃣  SET YOUR TIME RANGE (edit at top of file):
   START_DATE = '2025-11-05'  # When to begin
   START_TIME = '08:00'        # First message time
   END_DATE = '2025-11-08'     # When to end
   END_TIME = '18:00'          # Last message time

2️⃣  CONFIGURE BOT CREDENTIALS:
   BOT_TOKEN = 'your_token_here'
   GUILD_ID = 123456789

3️⃣  INSTALL DEPENDENCIES:
   pip install discord.py

4️⃣  RUN THE BOT:
   python discord_scheduler.py

📖 For detailed setup instructions, see README.md

⏰ HOW IT WORKS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
• Messages use relative timing (day 0-4, hour 8-19)
• Timestamps are calculated based on YOUR date/time range
• All 95+ messages are proportionally distributed
• Bot maintains natural conversation flow
• Messages adapt to any schedule length you choose

💡 TIPS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✓ Test with a short range first (e.g., 2 hours)
✓ Use a VPS or always-on computer for long ranges
✓ Keep terminal window open while running
✓ Check README.md for troubleshooting help

⚠️  IMPORTANT:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
• End time MUST be after start time
• Bot uses your system's local time
• Never share your bot token publicly
• Ensure bot has proper Discord permissions 

═══════════════════════════════════════════════════════════════
    """.format(START_DATE=START_DATE, START_TIME=START_TIME, 
               END_DATE=END_DATE, END_TIME=END_TIME))
    
    try:
        bot.run(BOT_TOKEN)
    except discord.LoginFailure:
        print("\n❌ Error: Invalid bot token. Please check your token and try again.")
    except Exception as e:
        print(f"\n❌ Error: {e}")