//! Stopwatch with lap times, driven by simulated time.

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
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
    let h: u64 = h.parse().ok()?;
    let m: u64 = m.parse().ok()?;
    let s: u64 = s.parse().ok()?;
    if m >= 60 || s >= 60 {
        return None;
    }
    h.checked_mul(3600)?.checked_add(m * 60 + s)
}

pub fn format_time(seconds: u64) -> String {
    format!("{:02}:{:02}:{:02}", seconds / 3600, (seconds % 3600) / 60, seconds % 60)
}

pub struct Stopwatch {
    state: State,
    current: u64,
    laps: Vec<u64>,
}

impl Stopwatch {
    pub fn new() -> Self {
        Stopwatch { state: State::Ready, current: 0, laps: Vec::new() }
    }

    pub fn state(&self) -> State {
        self.state
    }

    pub fn start(&mut self) -> bool {
        match self.state {
            State::Ready | State::Stopped => {
                self.state = State::Running;
                true
            }
            State::Running => false,
        }
    }

    pub fn stop(&mut self) -> bool {
        if self.state != State::Running {
            return false;
        }
        self.state = State::Stopped;
        true
    }

    pub fn lap(&mut self) -> bool {
        if self.state != State::Running {
            return false;
        }
        self.laps.push(self.current);
        self.current = 0;
        true
    }

    pub fn reset(&mut self) -> bool {
        if self.state != State::Stopped {
            return false;
        }
        self.state = State::Ready;
        self.current = 0;
        self.laps.clear();
        true
    }

    pub fn advance(&mut self, seconds: u64) {
        if self.state == State::Running {
            self.current = self.current.saturating_add(seconds);
        }
    }

    pub fn current_lap(&self) -> u64 {
        self.current
    }

    pub fn previous_laps(&self) -> &[u64] {
        &self.laps
    }

    pub fn total(&self) -> u64 {
        self.laps.iter().fold(self.current, |acc, &t| acc.saturating_add(t))
    }
}

impl Default for Stopwatch {
    fn default() -> Self {
        Self::new()
    }
}

fn ok_or_error(ok: bool) -> String {
    if ok { "ok" } else { "error" }.to_string()
}

pub fn run(operations: &[(String, String)]) -> Vec<String> {
    let mut sw = Stopwatch::new();
    let mut out = Vec::with_capacity(operations.len());
    for (name, arg) in operations {
        let res = match name.as_str() {
            "start" => ok_or_error(sw.start()),
            "stop" => ok_or_error(sw.stop()),
            "lap" => ok_or_error(sw.lap()),
            "reset" => ok_or_error(sw.reset()),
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
        };
        out.push(res);
    }
    out
}
