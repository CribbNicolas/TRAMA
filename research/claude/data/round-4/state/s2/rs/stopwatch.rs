//! Lap-tracking stopwatch driven by simulated time.

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum State {
    Ready,
    Running,
    Stopped,
}

impl State {
    fn as_str(self) -> &'static str {
        match self {
            State::Ready => "ready",
            State::Running => "running",
            State::Stopped => "stopped",
        }
    }
}

#[derive(Debug)]
pub struct InvalidTransition;

/// Parses `HH:MM:SS` (at least two hour digits) into seconds.
pub fn parse_time(text: &str) -> Option<u64> {
    let parts: Vec<&str> = text.split(':').collect();
    if parts.len() != 3 {
        return None;
    }
    let (h, m, s) = (parts[0], parts[1], parts[2]);
    if h.len() < 2 || m.len() != 2 || s.len() != 2 {
        return None;
    }
    let all_digits = |p: &str| p.bytes().all(|b| b.is_ascii_digit());
    if !all_digits(h) || !all_digits(m) || !all_digits(s) {
        return None;
    }
    let hours: u64 = h.parse().ok()?;
    let minutes: u64 = m.parse().ok()?;
    let seconds: u64 = s.parse().ok()?;
    if minutes >= 60 || seconds >= 60 {
        return None;
    }
    hours.checked_mul(3600)?.checked_add(minutes * 60 + seconds)
}

pub fn format_time(total: u64) -> String {
    let hours = total / 3600;
    let minutes = (total % 3600) / 60;
    let seconds = total % 60;
    format!("{:02}:{:02}:{:02}", hours, minutes, seconds)
}

pub struct Stopwatch {
    state: State,
    current_lap: u64,
    previous_laps: Vec<u64>,
}

impl Stopwatch {
    pub fn new() -> Self {
        Stopwatch { state: State::Ready, current_lap: 0, previous_laps: Vec::new() }
    }

    pub fn state(&self) -> State {
        self.state
    }

    pub fn current_lap(&self) -> u64 {
        self.current_lap
    }

    pub fn previous_laps(&self) -> &[u64] {
        &self.previous_laps
    }

    pub fn total(&self) -> u64 {
        self.current_lap + self.previous_laps.iter().sum::<u64>()
    }

    pub fn start(&mut self) -> Result<(), InvalidTransition> {
        match self.state {
            State::Ready | State::Stopped => {
                self.state = State::Running;
                Ok(())
            }
            State::Running => Err(InvalidTransition),
        }
    }

    pub fn stop(&mut self) -> Result<(), InvalidTransition> {
        if self.state != State::Running {
            return Err(InvalidTransition);
        }
        self.state = State::Stopped;
        Ok(())
    }

    pub fn lap(&mut self) -> Result<(), InvalidTransition> {
        if self.state != State::Running {
            return Err(InvalidTransition);
        }
        self.previous_laps.push(self.current_lap);
        self.current_lap = 0;
        Ok(())
    }

    pub fn reset(&mut self) -> Result<(), InvalidTransition> {
        if self.state != State::Stopped {
            return Err(InvalidTransition);
        }
        self.state = State::Ready;
        self.current_lap = 0;
        self.previous_laps.clear();
        Ok(())
    }

    pub fn advance(&mut self, seconds: u64) {
        if self.state == State::Running {
            self.current_lap += seconds;
        }
    }
}

impl Default for Stopwatch {
    fn default() -> Self {
        Self::new()
    }
}

fn status(r: Result<(), InvalidTransition>) -> String {
    match r {
        Ok(()) => "ok".to_string(),
        Err(_) => "error".to_string(),
    }
}

pub fn run(ops: &[(String, String)]) -> Vec<String> {
    let mut sw = Stopwatch::new();
    ops.iter()
        .map(|(name, arg)| match name.as_str() {
            "start" => status(sw.start()),
            "stop" => status(sw.stop()),
            "lap" => status(sw.lap()),
            "reset" => status(sw.reset()),
            "advance" => match parse_time(arg) {
                Some(secs) => {
                    sw.advance(secs);
                    "ok".to_string()
                }
                None => "error".to_string(),
            },
            "state" => sw.state().as_str().to_string(),
            "current_lap" => format_time(sw.current_lap()),
            "previous_laps" => {
                let parts: Vec<String> =
                    sw.previous_laps().iter().map(|&t| format_time(t)).collect();
                format!("[{}]", parts.join(","))
            }
            "total" => format_time(sw.total()),
            _ => "error".to_string(),
        })
        .collect()
}
