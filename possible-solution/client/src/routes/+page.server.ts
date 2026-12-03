// // create sveltekit server function to return data to page on load
// export async function load({ fetch }) {
//   const res = await fetch(`http://localhost:5000/predict?day_of_week=3&airport_id=14771`)
//   const result = await res.json()
//   console.log(result)
//   return result
// }

export async function load({ fetch }) {
  const res = await fetch(`http://localhost:5000/airports`);
  if (!res.ok) {
    throw new Error('Airport service is unavailable');
  }
  const airports = await res.json();
  return {airports};
}

export const actions = {
  getDelay: async ({fetch, request}) => {
    const data = await request.formData();
    const dayOfWeek = Number(data.get('day'));
    const airportId = Number(data.get('airport'));

    if (!Number.isInteger(dayOfWeek) || dayOfWeek < 1 || dayOfWeek > 7) {
      return {error: 'Choose a valid day'};
    }
    if (!Number.isInteger(airportId) || airportId <= 0) {
      return {error: 'Choose a valid airport'};
    }

    const params = new URLSearchParams({
      day_of_week: String(dayOfWeek),
      airport_id: String(airportId)
    });
    const res = await fetch(`http://localhost:5000/predict?${params}`)
    if (!res.ok) {
      return {error: 'The delay service is unavailable'};
    }
    const result = await res.json();
    return {result};
  }
}